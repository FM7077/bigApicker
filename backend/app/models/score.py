from datetime import date, datetime

from sqlalchemy import Date, DateTime, Float, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class StockScore(Base):
    __tablename__ = "stock_scores"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    stock_code: Mapped[str] = mapped_column(ForeignKey("stocks.code"), index=True)
    trade_date: Mapped[date] = mapped_column(Date, index=True)
    total_score: Mapped[float] = mapped_column(Float)
    grade: Mapped[str] = mapped_column(String(16), index=True)
    summary: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class ScoreFactor(Base):
    __tablename__ = "score_factors"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    score_id: Mapped[int] = mapped_column(ForeignKey("stock_scores.id"), index=True)
    factor_name: Mapped[str] = mapped_column(String(64))
    factor_key: Mapped[str] = mapped_column(String(64))
    value: Mapped[float] = mapped_column(Float)
    explanation: Mapped[str | None] = mapped_column(Text, nullable=True)
