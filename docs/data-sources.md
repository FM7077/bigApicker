# Data Source Notes

## MVP Choice

AkShare is the MVP primary data source because it is Python-friendly and broad enough for quotes, boards, concepts, limit-up pools, and money-flow experiments.

## Source Matrix

| Source | Role | Credentials | Strength | Risk |
| --- | --- | --- | --- | --- |
| AkShare | MVP primary | None for many public endpoints | Fast iteration, broad coverage | Public endpoints can change |
| BaoStock | Historical K-line backup | Account/login flow may be needed | Free historical data | Less suitable for real-time limit-up workflow |
| Tushare Pro | Optional stable enhancement | Token and points/permissions | Structured API | Permission limits |
| JoinQuant/JQData | Optional advanced quant data | Account/service permission | Rich quant data | Paid/limited access |
| Wind/Choice/iFinD | Production-grade option | Commercial license | Stable and authoritative | Expensive for personal MVP |

## Normalization Rules

- Stock code: `000001.SZ`, `600000.SH`.
- Date: `YYYY-MM-DD`.
- Percent values: numeric percentage, for example `10.01`.
- Missing values: `null`/`None`.
- Monetary fields must declare their unit in field name or schema docs.

## Fallback Strategy

- If real-time quotes fail, use the latest cached snapshot and mark `data_status=stale`.
- If limit-up pool fails, keep the ranking endpoint available and show a data-source warning.
- If board/concept/money-flow data is missing, score that factor as neutral until real scoring is implemented.
