from abc import ABC, abstractmethod


class MarketDataProvider(ABC):
    @abstractmethod
    def get_stock_list(self) -> list[dict]:
        raise NotImplementedError

    @abstractmethod
    def get_trading_calendar(self, start_date: str, end_date: str) -> list[dict]:
        raise NotImplementedError

    @abstractmethod
    def get_realtime_quotes(self) -> list[dict]:
        raise NotImplementedError

    @abstractmethod
    def get_limit_up_pool(self, trade_date: str) -> list[dict]:
        raise NotImplementedError

    @abstractmethod
    def get_sector_boards(self, trade_date: str) -> list[dict]:
        raise NotImplementedError

    @abstractmethod
    def get_concepts(self, trade_date: str) -> list[dict]:
        raise NotImplementedError

    @abstractmethod
    def get_daily_bars(self, code: str, start_date: str, end_date: str) -> list[dict]:
        raise NotImplementedError

    @abstractmethod
    def get_money_flow(self, trade_date: str) -> list[dict]:
        raise NotImplementedError
