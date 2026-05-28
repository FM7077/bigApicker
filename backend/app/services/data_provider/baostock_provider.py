from app.services.data_provider.base import MarketDataProvider


class BaoStockProvider(MarketDataProvider):
    def get_stock_list(self) -> list[dict]:
        return []

    def get_trading_calendar(self, start_date: str, end_date: str) -> list[dict]:
        return []

    def get_realtime_quotes(self) -> list[dict]:
        return []

    def get_limit_up_pool(self, trade_date: str) -> list[dict]:
        return []

    def get_sector_boards(self, trade_date: str) -> list[dict]:
        return []

    def get_concepts(self, trade_date: str) -> list[dict]:
        return []

    def get_daily_bars(self, code: str, start_date: str, end_date: str) -> list[dict]:
        return []

    def get_money_flow(self, trade_date: str) -> list[dict]:
        return []
