from datetime import date

TODAY = date.today().isoformat()

RANKINGS = [
    {
        "rank": 1,
        "code": "600969.SH",
        "name": "郴电国际",
        "total_score": 82.6,
        "latest_price": 8.79,
        "pct_change": 10.01,
        "sector": "水力发电",
        "concepts": ["电力", "国企改革"],
        "grade": "A",
        "factors": {"auction": 91, "theme": 78, "limit_up": 92, "volume_price": 74, "sector": 86, "capital": 72},
        "first_limit_time": "09:36",
        "consecutive_limit_count": 2,
        "break_limit_count": 0,
        "volume_ratio": 1.38,
        "reason": "电力板块活跃，涨停生态和竞价强度靠前。",
    },
    {
        "rank": 2,
        "code": "002137.SZ",
        "name": "实益达",
        "total_score": 82.4,
        "latest_price": 8.79,
        "pct_change": 1.38,
        "sector": "元器件",
        "concepts": ["电子元件", "消费电子"],
        "grade": "A",
        "factors": {"auction": 82, "theme": 84, "limit_up": 79, "volume_price": 77, "sector": 81, "capital": 75},
        "first_limit_time": None,
        "consecutive_limit_count": 0,
        "break_limit_count": 0,
        "volume_ratio": 0.81,
        "reason": "题材发酵较强，板块内资金承接较好。",
    },
    {
        "rank": 3,
        "code": "002533.SZ",
        "name": "金杯电工",
        "total_score": 81.9,
        "latest_price": 12.94,
        "pct_change": 7.40,
        "sector": "电气设备",
        "concepts": ["特高压", "智能电网"],
        "grade": "A",
        "factors": {"auction": 88, "theme": 86, "limit_up": 80, "volume_price": 79, "sector": 82, "capital": 77},
        "first_limit_time": "10:12",
        "consecutive_limit_count": 1,
        "break_limit_count": 1,
        "volume_ratio": 1.46,
        "reason": "电气设备分支强势，量价和题材共振。",
    },
    {
        "rank": 4,
        "code": "600792.SH",
        "name": "云煤能源",
        "total_score": 79.9,
        "latest_price": 4.26,
        "pct_change": 1.91,
        "sector": "焦炭加工",
        "concepts": ["煤炭", "云南国资"],
        "grade": "B",
        "factors": {"auction": 76, "theme": 80, "limit_up": 77, "volume_price": 74, "sector": 79, "capital": 70},
        "first_limit_time": None,
        "consecutive_limit_count": 0,
        "break_limit_count": 0,
        "volume_ratio": 0.80,
        "reason": "资源品轮动，板块热度抬升但涨停生态一般。",
    },
    {
        "rank": 5,
        "code": "603950.SH",
        "name": "长源东谷",
        "total_score": 79.3,
        "latest_price": 7.13,
        "pct_change": 2.49,
        "sector": "汽车配件",
        "concepts": ["汽车零部件", "新能源车"],
        "grade": "B",
        "factors": {"auction": 73, "theme": 77, "limit_up": 75, "volume_price": 82, "sector": 78, "capital": 71},
        "first_limit_time": None,
        "consecutive_limit_count": 0,
        "break_limit_count": 0,
        "volume_ratio": 1.13,
        "reason": "汽车配件板块活跃，量价关系改善。",
    },
    {
        "rank": 6,
        "code": "002669.SZ",
        "name": "康达新材",
        "total_score": 79.2,
        "latest_price": 13.87,
        "pct_change": 0.65,
        "sector": "化工原料",
        "concepts": ["胶粘剂", "军工"],
        "grade": "B",
        "factors": {"auction": 75, "theme": 79, "limit_up": 73, "volume_price": 76, "sector": 78, "capital": 74},
        "first_limit_time": None,
        "consecutive_limit_count": 0,
        "break_limit_count": 0,
        "volume_ratio": 0.95,
        "reason": "题材辨识度尚可，资金行为保持中性偏强。",
    },
]

SECTORS = [
    {"name": "元器件", "pct_change": 2.3, "heat_score": 88, "limit_up_count": 5, "stock_count": 38},
    {"name": "汽车配件", "pct_change": 1.9, "heat_score": 84, "limit_up_count": 4, "stock_count": 42},
    {"name": "半导体", "pct_change": 1.6, "heat_score": 79, "limit_up_count": 3, "stock_count": 51},
    {"name": "水力发电", "pct_change": 1.4, "heat_score": 76, "limit_up_count": 2, "stock_count": 18},
    {"name": "电气设备", "pct_change": 1.2, "heat_score": 72, "limit_up_count": 2, "stock_count": 47},
]


def get_overview() -> dict:
    return {
        "trade_date": TODAY,
        "status": "trading",
        "updated_at": f"{TODAY} 14:35:00",
        "up_count": 3126,
        "down_count": 1815,
        "limit_up_count": 72,
        "limit_down_count": 5,
        "break_limit_rate": 21.8,
        "total_amount_billion": 9213.6,
        "data_status": "mock",
    }


def get_stock(code: str) -> dict | None:
    return next((item for item in RANKINGS if item["code"].lower() == code.lower()), None)


def get_detail(code: str) -> dict | None:
    item = get_stock(code)
    if not item:
        return None
    return {
        **item,
        "recent_scores": [65.2, 68.4, 71.1, 74.9, item["total_score"]],
        "kline": [
            {"date": "2026-05-22", "open": 7.8, "close": 7.95, "high": 8.05, "low": 7.72},
            {"date": "2026-05-25", "open": 7.98, "close": 8.12, "high": 8.2, "low": 7.91},
            {"date": "2026-05-26", "open": 8.15, "close": 8.28, "high": 8.36, "low": 8.02},
            {"date": "2026-05-27", "open": 8.31, "close": 8.55, "high": 8.62, "low": 8.21},
            {"date": TODAY, "open": 8.58, "close": item["latest_price"], "high": item["latest_price"], "low": 8.44},
        ],
    }
