from datetime import date, datetime

from sqlalchemy import delete
from sqlalchemy.orm import Session

from app.core.logging import get_logger
from app.core.config import settings
from app.models.analysis import JobRun
from app.models.market_data import DailyQuote, LimitUpPool, RealtimeQuote, Sector, StockSector, TradingDay
from app.models.stock import Concept, Stock, StockConcept
from app.services.data_provider.akshare_provider import AkShareProvider
from app.services.data_provider.normalizer import normalize_code, to_float
from app.services.mock_data import RANKINGS, SECTORS

logger = get_logger(__name__)


class MarketSyncService:
    def __init__(self, db: Session, provider: AkShareProvider | None = None) -> None:
        self.db = db
        self.provider = provider or AkShareProvider()

    def _job(self, name: str) -> JobRun:
        job = JobRun(job_name=name, status="running", provider="akshare", started_at=datetime.utcnow())
        self.db.add(job)
        self.db.commit()
        self.db.refresh(job)
        return job

    def _finish(self, job: JobRun, status: str, message: str, stats: dict | None = None) -> None:
        job.status = status
        job.finished_at = datetime.utcnow()
        job.message = message
        job.stats = stats or {}
        self.db.commit()

    def sync_stock_list(self) -> int:
        job = self._job("sync_stock_list")
        rows = self.provider.get_stock_list()
        for row in rows:
            stock = self.db.get(Stock, row["code"]) or Stock(code=row["code"], name=row["name"], exchange=row["exchange"])
            stock.name = row["name"]
            stock.exchange = row["exchange"]
            stock.is_st = row.get("is_st", False)
            stock.is_delisting_risk = row.get("is_delisting_risk", False)
            stock.is_active = True
            self.db.add(stock)
        self.db.commit()
        status = "success" if rows else "warning"
        self._finish(job, status, f"synced {len(rows)} stocks", {"stock_count": len(rows)})
        return len(rows)

    def sync_trading_calendar(self, trade_date: date) -> int:
        job = self._job("sync_trading_calendar")
        rows = self.provider.get_trading_calendar(f"{trade_date.year}-01-01", f"{trade_date.year}-12-31")
        if not rows:
            rows = [{"trade_date": trade_date.isoformat(), "is_open": trade_date.weekday() < 5}]
        count = 0
        for row in rows:
            raw_date = str(row.get("trade_date", ""))[:10]
            try:
                day = date.fromisoformat(raw_date)
            except ValueError:
                continue
            self.db.merge(TradingDay(trade_date=day, is_open=bool(row.get("is_open", True))))
            count += 1
        self.db.commit()
        self._finish(job, "success" if count else "warning", f"synced {count} trading days", {"trading_day_count": count})
        return count

    def sync_market_snapshot(self, trade_date: date) -> dict:
        job = self._job("sync_market_snapshot")
        stats = {
            "realtime_count": 0,
            "limit_up_count": 0,
            "sector_count": 0,
            "concept_count": 0,
            "daily_bar_count": 0,
            "fallback_candidates": len(RANKINGS) if settings.allow_mock_data else 0,
        }

        realtime_rows = self.provider.get_realtime_quotes()
        stats["realtime_count"] = len(realtime_rows)
        limit_rows = self.provider.get_limit_up_pool(trade_date.isoformat())
        stats["limit_up_count"] = len(limit_rows)

        if settings.allow_mock_data:
            fallback_codes = [normalize_code(item["code"]) for item in RANKINGS]
            self.db.execute(delete(DailyQuote).where(DailyQuote.trade_date == trade_date, DailyQuote.stock_code.in_(fallback_codes)))
            self.db.execute(delete(LimitUpPool).where(LimitUpPool.trade_date == trade_date, LimitUpPool.stock_code.in_(fallback_codes)))

        sectors = self.provider.get_sector_boards(trade_date.isoformat())
        if sectors:
            for row in sectors[:100]:
                name = str(row.get("板块名称") or row.get("名称") or row.get("name") or "").strip()
                if not name:
                    continue
                sector = self.db.query(Sector).filter(Sector.name == name).one_or_none() or Sector(name=name)
                sector.pct_change = to_float(row.get("涨跌幅"))
                sector.heat_score = min(100, max(0, (sector.pct_change or 0) * 8 + 60))
                self.db.add(sector)
                stats["sector_count"] += 1

        if settings.allow_mock_data:
            # Fallback candidate snapshot keeps the app useful when public endpoints fail.
            for sector_row in SECTORS:
                sector = self.db.query(Sector).filter(Sector.name == sector_row["name"]).one_or_none() or Sector(name=sector_row["name"])
                sector.pct_change = sector_row["pct_change"]
                sector.heat_score = sector_row["heat_score"]
                self.db.add(sector)

            for item in RANKINGS:
                code = normalize_code(item["code"])
                stock = self.db.get(Stock, code) or Stock(code=code, name=item["name"], exchange=code.split(".")[-1])
                stock.name = item["name"]
                stock.board = item["sector"]
                self.db.add(stock)
                self.db.flush()

                quote = self.db.get(RealtimeQuote, code) or RealtimeQuote(stock_code=code)
                quote.latest_price = item["latest_price"]
                quote.pct_change = item["pct_change"]
                quote.volume_ratio = item.get("volume_ratio")
                quote.updated_at = datetime.utcnow()
                self.db.add(quote)

                daily = DailyQuote(
                    stock_code=code,
                    trade_date=trade_date,
                    close=item["latest_price"],
                    pct_change=item["pct_change"],
                )
                self.db.add(daily)
                stats["daily_bar_count"] += 1

                if item.get("first_limit_time"):
                    self.db.add(
                        LimitUpPool(
                            stock_code=code,
                            trade_date=trade_date,
                            first_limit_time=item.get("first_limit_time"),
                            consecutive_limit_count=item.get("consecutive_limit_count") or 1,
                            break_limit_count=item.get("break_limit_count") or 0,
                        )
                    )

                sector = self.db.query(Sector).filter(Sector.name == item["sector"]).one_or_none()
                if sector:
                    self.db.merge(StockSector(stock_code=code, sector_id=sector.id))

                for concept_name in item.get("concepts", []):
                    concept = self.db.query(Concept).filter(Concept.name == concept_name).one_or_none() or Concept(name=concept_name)
                    self.db.add(concept)
                    self.db.flush()
                    self.db.merge(StockConcept(stock_code=code, concept_id=concept.id))
                    stats["concept_count"] += 1
        self.db.commit()
        message = "market snapshot synced"
        if settings.allow_mock_data:
            message += " with fallback candidates"
        self._finish(job, "success", message, stats)
        return stats
