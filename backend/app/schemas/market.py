from pydantic import BaseModel


class MarketOverview(BaseModel):
    trade_date: str
    status: str
    updated_at: str
    up_count: int
    down_count: int
    limit_up_count: int
    limit_down_count: int
    break_limit_rate: float
    total_amount_billion: float
    data_status: str = "mock"


class SectorHeat(BaseModel):
    name: str
    pct_change: float
    heat_score: float
    limit_up_count: int
    stock_count: int
