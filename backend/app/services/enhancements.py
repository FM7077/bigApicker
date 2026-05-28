import csv
import json
from io import StringIO
from pathlib import Path
from typing import Any

from app.services.scoring.config import FACTOR_WEIGHTS

DATA_DIR = Path(__file__).resolve().parents[3] / "data"
CONFIG_DIR = DATA_DIR / "config"
WATCHLIST_FILE = CONFIG_DIR / "watchlist.json"
SCORING_FILE = CONFIG_DIR / "scoring_weights.json"
NOTIFICATION_FILE = CONFIG_DIR / "notifications.json"


def _ensure() -> None:
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)


def load_scoring_weights() -> dict[str, float]:
    _ensure()
    if SCORING_FILE.exists():
        return json.loads(SCORING_FILE.read_text(encoding="utf-8"))
    return FACTOR_WEIGHTS.copy()


def save_scoring_weights(weights: dict[str, float]) -> dict[str, float]:
    _ensure()
    merged = FACTOR_WEIGHTS.copy()
    for key, value in weights.items():
        if key in merged:
            merged[key] = float(value)
    SCORING_FILE.write_text(json.dumps(merged, ensure_ascii=False, indent=2), encoding="utf-8")
    return merged


def load_watchlist() -> list[str]:
    _ensure()
    if not WATCHLIST_FILE.exists():
        return []
    return json.loads(WATCHLIST_FILE.read_text(encoding="utf-8"))


def save_watchlist(codes: list[str]) -> list[str]:
    _ensure()
    unique = sorted({code.strip().upper() for code in codes if code.strip()})
    WATCHLIST_FILE.write_text(json.dumps(unique, ensure_ascii=False, indent=2), encoding="utf-8")
    return unique


def load_notifications() -> dict[str, Any]:
    _ensure()
    if NOTIFICATION_FILE.exists():
        return json.loads(NOTIFICATION_FILE.read_text(encoding="utf-8"))
    return {"telegram_bot_token": "", "telegram_chat_id": "", "wechat_webhook": "", "email_to": ""}


def save_notifications(payload: dict[str, Any]) -> dict[str, Any]:
    _ensure()
    current = load_notifications()
    current.update({key: value for key, value in payload.items() if key in current})
    NOTIFICATION_FILE.write_text(json.dumps(current, ensure_ascii=False, indent=2), encoding="utf-8")
    return current


def rankings_to_csv(rows: list[dict]) -> str:
    output = StringIO()
    writer = csv.DictWriter(
        output,
        fieldnames=["rank", "code", "name", "total_score", "grade", "latest_price", "pct_change", "sector", "concepts", "reason"],
    )
    writer.writeheader()
    for row in rows:
        writer.writerow(
            {
                "rank": row.get("rank"),
                "code": row.get("code"),
                "name": row.get("name"),
                "total_score": row.get("total_score"),
                "grade": row.get("grade"),
                "latest_price": row.get("latest_price"),
                "pct_change": row.get("pct_change"),
                "sector": row.get("sector"),
                "concepts": ";".join(row.get("concepts", [])),
                "reason": row.get("reason"),
            }
        )
    return output.getvalue()
