from datetime import date, datetime
from typing import Any


def normalize_code(code: str) -> str:
    raw = str(code).strip().upper().replace(".", "")
    if raw.endswith("SH") or raw.startswith("6"):
        digits = raw.replace("SH", "")
        return f"{digits.zfill(6)}.SH"
    if raw.endswith("SZ") or raw.startswith(("0", "3")):
        digits = raw.replace("SZ", "")
        return f"{digits.zfill(6)}.SZ"
    if raw.endswith("BJ") or raw.startswith(("4", "8")):
        digits = raw.replace("BJ", "")
        return f"{digits.zfill(6)}.BJ"
    return raw


def normalize_date(value: Any) -> str | None:
    if value in (None, ""):
        return None
    if isinstance(value, date):
        return value.isoformat()
    text = str(value).strip()
    for fmt in ("%Y-%m-%d", "%Y%m%d", "%Y/%m/%d"):
        try:
            return datetime.strptime(text, fmt).date().isoformat()
        except ValueError:
            continue
    return text


def to_float(value: Any) -> float | None:
    if value in (None, "", "-", "--"):
        return None
    try:
        return float(str(value).replace("%", "").replace(",", ""))
    except ValueError:
        return None


def normalize_stock_row(row: dict[str, Any]) -> dict[str, Any]:
    code = row.get("代码") or row.get("code") or row.get("symbol") or ""
    name = row.get("名称") or row.get("name") or ""
    normalized = normalize_code(str(code))
    return {
        "code": normalized,
        "name": str(name),
        "exchange": normalized.split(".")[-1] if "." in normalized else "",
        "is_st": "ST" in str(name).upper(),
        "is_delisting_risk": "退" in str(name),
    }
