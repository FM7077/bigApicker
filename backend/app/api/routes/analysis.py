from datetime import date as date_type

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import get_db
from app.models.analysis import LLMAnalysis
from app.schemas.analysis import AnalysisResult, LLMStatus
from app.services.llm.providers.codex_oauth_provider import CodexOAuthProvider
from app.services.llm.service import LLMService
from app.services.mock_data import get_overview
from app.services.ranking_service import get_stock_detail_from_db, rankings_from_db

router = APIRouter()


@router.get("/llm/status", response_model=LLMStatus)
def llm_status() -> dict:
    return LLMService().status()


@router.post("/llm/login")
def llm_login_instructions() -> dict:
    provider = CodexOAuthProvider()
    return provider.build_login_instructions()


@router.delete("/llm/token")
def clear_llm_token() -> dict:
    provider = CodexOAuthProvider()
    provider.clear_token()
    return {"status": "cleared"}


@router.get("/stocks/{code}", response_model=AnalysisResult)
async def stock_analysis(code: str, date: str | None = None, db: Session = Depends(get_db)) -> dict:
    trade_date = _trade_date(date)
    cached = _get_cached(db, "stock", trade_date, code)
    if cached:
        return cached.result_json
    return await _generate_stock(code, trade_date, db, force=False)


@router.post("/stocks/{code}/generate", response_model=AnalysisResult)
async def generate_stock_analysis(
    code: str,
    date: str | None = None,
    force: bool = Query(default=False),
    db: Session = Depends(get_db),
) -> dict:
    return await _generate_stock(code, _trade_date(date), db, force=force)


@router.post("/daily-review/generate", response_model=AnalysisResult)
async def generate_daily_review(
    date: str | None = None,
    force: bool = Query(default=False),
    db: Session = Depends(get_db),
) -> dict:
    trade_date = _trade_date(date)
    cached = _get_cached(db, "daily", trade_date, None)
    if cached and not force:
        return cached.result_json

    payload = {
        "overview": get_overview() if settings.allow_mock_data else {"trade_date": trade_date.isoformat(), "data_status": "db"},
        "top_rankings": rankings_from_db(db, trade_date)[:8],
    }
    result = await LLMService().generate_daily_review(payload, trade_date.isoformat())
    return _save_analysis(db, None, trade_date, "daily", result.model_dump(), str(payload), force=force).result_json


@router.post("/sector-review/generate", response_model=AnalysisResult)
async def generate_sector_review(
    sector: str = "热门板块",
    date: str | None = None,
    force: bool = Query(default=False),
    db: Session = Depends(get_db),
) -> dict:
    trade_date = _trade_date(date)
    key = f"sector:{sector}"
    cached = _get_cached(db, key, trade_date, None)
    if cached and not force:
        return cached.result_json

    payload = {
        "name": sector,
        "rankings": rankings_from_db(db, trade_date, sector=sector)[:8],
    }
    result = await LLMService().generate_sector_review(payload, trade_date.isoformat())
    return _save_analysis(db, None, trade_date, key, result.model_dump(), str(payload), force=force).result_json


async def _generate_stock(code: str, trade_date: date_type, db: Session, force: bool) -> dict:
    cached = _get_cached(db, "stock", trade_date, code)
    if cached and not force:
        return cached.result_json

    item = get_stock_detail_from_db(db, code, trade_date)
    if not item:
        raise HTTPException(status_code=404, detail="Stock not found")

    result = await LLMService().generate_stock_analysis(item, trade_date.isoformat())
    return _save_analysis(db, code, trade_date, "stock", result.model_dump(), str(item), force=force).result_json


def _trade_date(value: str | None) -> date_type:
    if value:
        return date_type.fromisoformat(value)
    return date_type.today()


def _get_cached(db: Session, analysis_type: str, trade_date: date_type, code: str | None) -> LLMAnalysis | None:
    query = db.query(LLMAnalysis).filter(
        LLMAnalysis.trade_date == trade_date,
        LLMAnalysis.analysis_type == analysis_type,
    )
    if code:
        query = query.filter(LLMAnalysis.stock_code == code)
    else:
        query = query.filter(LLMAnalysis.stock_code.is_(None))
    return query.order_by(LLMAnalysis.created_at.desc()).first()


def _save_analysis(
    db: Session,
    code: str | None,
    trade_date: date_type,
    analysis_type: str,
    result: dict,
    prompt_snapshot: str,
    force: bool,
) -> LLMAnalysis:
    if force:
        db.query(LLMAnalysis).filter(
            LLMAnalysis.stock_code == code,
            LLMAnalysis.trade_date == trade_date,
            LLMAnalysis.analysis_type == analysis_type,
        ).delete()

    existing = _get_cached(db, analysis_type, trade_date, code)
    if existing:
        return existing

    row = LLMAnalysis(
        stock_code=code,
        trade_date=trade_date,
        analysis_type=analysis_type,
        model_name=settings.gpt_analysis_model,
        result_json=result,
        prompt_snapshot=prompt_snapshot[:4000],
    )
    db.add(row)
    db.commit()
    db.refresh(row)
    return row
