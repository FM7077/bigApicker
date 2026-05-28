from app.core.logging import get_logger
from app.services.data_provider.base import MarketDataProvider
from app.services.data_provider.normalizer import normalize_stock_row

logger = get_logger(__name__)


class AkShareProvider(MarketDataProvider):
    def _ak(self):
        import akshare as ak

        return ak

    def get_stock_list(self) -> list[dict]:
        try:
            df = self._ak().stock_info_a_code_name()
            return [normalize_stock_row(row) for row in df.to_dict("records")]
        except Exception as exc:
            logger.warning("AkShare stock list failed: %s", exc)
            return []

    def get_trading_calendar(self, start_date: str, end_date: str) -> list[dict]:
        try:
            df = self._ak().tool_trade_date_hist_sina()
            rows = df.to_dict("records")
            return [
                {"trade_date": str(row.get("trade_date") or row.get("交易日")), "is_open": True}
                for row in rows
                if start_date <= str(row.get("trade_date") or row.get("交易日")) <= end_date
            ]
        except Exception as exc:
            logger.warning("AkShare trading calendar failed: %s", exc)
            return []

    def get_realtime_quotes(self) -> list[dict]:
        try:
            df = self._ak().stock_zh_a_spot_em()
            return df.to_dict("records")
        except Exception as exc:
            logger.warning("AkShare realtime quotes failed: %s", exc)
            return []

    def get_limit_up_pool(self, trade_date: str) -> list[dict]:
        try:
            df = self._ak().stock_zt_pool_em(date=trade_date.replace("-", ""))
            return df.to_dict("records")
        except Exception as exc:
            logger.warning("AkShare limit up pool failed: %s", exc)
            return []

    def get_sector_boards(self, trade_date: str) -> list[dict]:
        try:
            df = self._ak().stock_board_industry_name_em()
            return df.to_dict("records")
        except Exception as exc:
            logger.warning("AkShare sector boards failed: %s", exc)
            return []

    def get_concepts(self, trade_date: str) -> list[dict]:
        try:
            df = self._ak().stock_board_concept_name_em()
            return df.to_dict("records")
        except Exception as exc:
            logger.warning("AkShare concepts failed: %s", exc)
            return []

    def get_daily_bars(self, code: str, start_date: str, end_date: str) -> list[dict]:
        try:
            symbol = code.split(".")[0]
            df = self._ak().stock_zh_a_hist(
                symbol=symbol,
                period="daily",
                start_date=start_date.replace("-", ""),
                end_date=end_date.replace("-", ""),
                adjust="",
            )
            return df.to_dict("records")
        except Exception as exc:
            logger.warning("AkShare daily bars failed: %s", exc)
            return []

    def get_money_flow(self, trade_date: str) -> list[dict]:
        try:
            df = self._ak().stock_fund_flow_individual(symbol="即时")
            return df.to_dict("records")
        except Exception as exc:
            logger.warning("AkShare money flow failed: %s", exc)
            return []
