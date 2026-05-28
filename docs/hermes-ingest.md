# Hermes 写入 BigAPicker

BigAPicker 可以作为展示和存储层使用，Hermes 负责数据抓取、策略筛选和 GPT 分析。

## 接口

```text
POST /api/ingest/hermes/rankings
Content-Type: application/json
X-Hermes-Token: <HERMES_INGEST_TOKEN>
```

如果 `.env` 里的 `HERMES_INGEST_TOKEN` 为空，则不会校验该 header。建议部署时设置一个随机长 token。

## 示例

```json
{
  "trade_date": "2026-05-28",
  "source": "hermes",
  "replace": true,
  "items": [
    {
      "code": "600000.SH",
      "name": "浦发银行",
      "total_score": 81.5,
      "grade": "A",
      "latest_price": 10.2,
      "pct_change": 5.6,
      "sector": "银行",
      "concepts": ["金融", "大盘蓝筹"],
      "factors": {
        "auction": 80,
        "theme": 75,
        "limit_up": 60,
        "volume_price": 82,
        "sector": 78,
        "capital": 88
      },
      "first_limit_time": null,
      "consecutive_limit_count": 0,
      "break_limit_count": 0,
      "volume_ratio": 1.8,
      "turnover_rate": 3.2,
      "amount": 1234567890,
      "reason": "资金承接增强，板块热度较高。",
      "analysis": {
        "summary": "该股处于强势候选池前列。",
        "bullish_points": ["量价配合较好", "板块热度较高"],
        "risk_points": ["未涨停，强度需继续确认", "大盘波动可能影响延续性"],
        "concept_chain": ["银行", "金融"],
        "score_explanation": "评分主要来自资金、量价和板块热度。",
        "confidence": 0.72,
        "disclaimer": "仅为量化辅助分析，不构成投资建议"
      }
    }
  ]
}
```

`replace=true` 会先清理同一交易日的评分、日线、涨停池和分析，再写入 Hermes 的结果。

写入成功后，网站现有接口会直接读取数据库：

- `GET /api/rankings?date=2026-05-28`
- `GET /api/stocks/600000.SH?date=2026-05-28`
- `GET /api/analysis/stocks/600000.SH?date=2026-05-28`
