from datetime import date

from app.core.database import SessionLocal
from app.services.scoring.service import calculate_and_store_scores
from app.services.sync_service import MarketSyncService


def main() -> None:
    db = SessionLocal()
    try:
        today = date.today()
        service = MarketSyncService(db)
        stock_count = service.sync_stock_list()
        calendar_count = service.sync_trading_calendar(today)
        snapshot = service.sync_market_snapshot(today)
        score_count = calculate_and_store_scores(db, today)
        print({"stock_count": stock_count, "calendar_count": calendar_count, "snapshot": snapshot, "score_count": score_count})
    finally:
        db.close()


if __name__ == "__main__":
    main()
