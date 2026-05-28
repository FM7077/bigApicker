# A 股涨停/强势股智能筛选网站方案

## 1. 项目目标

构建一个面向 A 股交易日使用的股票筛选与评分网站，用于发现“上涨、涨停、连板、题材发酵、量价共振、竞价强势”的候选股票，并通过多维指标给出综合评分、推荐理由和风险提示。

系统需要支持：

- 交易日自动拉取行情、涨停、板块、题材、资金、竞价等数据。
- 通过规则因子和可配置权重筛选候选股票。
- 对候选股票进行总分排名，并展示各因子贡献。
- 接入大模型，生成个股推荐理由、题材解读、风险点和当日复盘。
- 支持 Docker Compose 一键部署。
- 页面风格参考用户提供的两张截图：左侧/主体为高密度数据表，右侧为 TOP 因子雷达图；顶部或主体区域展示涨停/强势股卡片流。

> 说明：本项目只做量化辅助分析和信息展示，不构成任何投资建议。

## 2. 推荐技术栈

### 2.1 前端

- 框架：Next.js 15 + React 19 + TypeScript
- UI：Tailwind CSS + shadcn/ui
- 图表：ECharts 或 Recharts
- 表格：TanStack Table
- 状态管理：Zustand
- 请求层：TanStack Query
- 图标：lucide-react

选择理由：

- Next.js 便于后续做 SSR、鉴权、管理后台和部署。
- TanStack Table 适合高密度股票列表、排序、筛选、固定列、虚拟滚动。
- ECharts 雷达图、K 线、热力图、柱状图能力更完整。
- shadcn/ui + Tailwind 方便快速实现接近截图的专业数据面板风格。

### 2.2 后端

- API 框架：FastAPI + Python 3.12
- 定时任务：APScheduler，后续可升级 Celery + Redis
- 数据处理：pandas + numpy
- 数据校验：Pydantic
- ORM：SQLAlchemy 2.x
- 迁移：Alembic
- 数据库：SQLite
- 缓存/队列：第一版不需要，后续数据量变大或需要多 worker 时再引入 Redis

选择理由：

- 股票数据处理天然适合 Python 生态。
- FastAPI 易于提供 REST API，也便于后续接入 SSE/WebSocket 实时推送。
- 个人使用场景优先降低部署复杂度，SQLite 足够存储行情、评分结果、模型分析文本。
- 如果后续需要多人访问、长期高频写入、复杂查询或任务队列，再平滑升级到 PostgreSQL + Redis。

### 2.3 数据源建议

优先分层设计，方便替换数据源：

- 免费开发期：AkShare、Tushare、东方财富公开数据接口。
- 生产增强：Tushare Pro、聚宽、Wind、同花顺 iFinD、Choice 等授权数据源。
- 新闻/题材：财联社、东方财富资讯、公告、互动易、交易所公告等，需要注意授权和合规。

建议抽象统一 `MarketDataProvider`：

- `get_realtime_quotes()`
- `get_limit_up_pool()`
- `get_auction_data()`
- `get_sector_board_data()`
- `get_money_flow()`
- `get_daily_bars()`
- `get_news_and_concepts()`

### 2.4 大模型接入

- 首选接入：ChatGPT Plus OAuth / Codex OAuth，参考 Hermes / OpenClaw 的订阅 OAuth provider 思路。
- 备用接入：OpenAI Platform API Key 或兼容 OpenAI SDK 的模型网关。
- 接入方式：后端统一封装 `LLMService` 和 `LLMProvider`，前端不直接接触 token 或 API Key。
- 使用场景：
  - 个股推荐理由生成。
  - 涨停原因和题材链路总结。
  - 当日热点板块复盘。
  - 评分异常解释。
  - 风险提示生成。

LLM 不直接决定买卖，只解释规则评分结果。所有模型输出需要落库，避免重复调用和额度浪费。

### 2.5 部署

- 容器编排：Docker Compose
- 服务组成：
  - `backend`: FastAPI，同时托管前端静态构建产物
  - `frontend`: Next.js 开发工程，构建后复制到 `backend/static`
  - `worker`: 定时任务/数据同步/评分计算，可与 backend 合并，第一版可不单独拆服务
  - `nginx`: 反向代理，可选
  - `postgres`: PostgreSQL，可选升级
  - `redis`: Redis，可选升级

## 3. 核心功能设计

### 3.1 股票筛选范围

默认关注：

- 当日涨停股。
- 接近涨停的强势股。
- 高开、强竞价、放量、资金流入明显个股。
- 热门题材、热门板块中的前排股。
- 连板股、昨日涨停今日继续强势股。

可排除：

- ST、退市整理、风险警示股。
- 流动性过低个股。
- 新股上市初期异常阶段。
- 停牌或数据缺失个股。

### 3.2 推荐评分因子

总分建议 0-100，可先使用规则加权，后续引入机器学习。

初始因子：

- 竞价抢筹：开盘涨幅、竞价成交额、竞价量比、竞价换手。
- 题材发酵：题材热度、同题材涨停数量、新闻/公告催化、题材持续性。
- 涨停生态：是否涨停、封单强度、首次封板时间、炸板次数、连板高度。
- 量价关系：量比、换手率、成交额、价格位置、近期波动。
- 板块强度：所属板块涨幅、板块内排名、板块资金流入。
- 资金行为：主力净流入、超大单净流入、北向/机构相关数据。
- 风险扣分：高位放量分歧、炸板频繁、监管风险、业绩异常、短期涨幅过大。

建议权重初始配置：

```text
竞价抢筹: 20
题材发酵: 20
涨停生态: 25
量价关系: 15
板块强度: 10
资金行为: 10
风险扣分: -0 到 -30
```

### 3.3 数据表主要字段

候选股列表字段：

- 排名
- 代码
- 名称
- 总分
- 收盘价/最新价
- 涨跌幅
- 板块
- 题材
- 竞价抢筹
- 题材发酵
- 涨停生态
- 量价关系
- 资金行为
- 首封时间
- 连板数
- 炸板次数
- 推荐等级
- 模型摘要

### 3.4 推荐等级

- S：强趋势/强涨停生态/题材核心，综合分 >= 85。
- A：多因子共振，综合分 75-85。
- B：局部强势，综合分 65-75。
- C：观察池，综合分 55-65。
- Risk：风险较高或数据异常。

## 4. 页面设计

### 4.1 整体风格

参考截图风格：

- 高密度专业数据看板。
- 浅色背景，灰白表格，少量红/绿/橙用于涨跌和强度。
- 卡片边框细、圆角小，避免营销风大卡片。
- 主要信息第一屏可见：榜单、评分、TOP 因子、涨停/强势股卡片。
- 页面像交易工作台，不做落地页。

### 4.2 首页布局

顶部区域：

- 日期选择器/交易日状态。
- 数据刷新时间。
- 市场状态：上涨家数、下跌家数、涨停数、跌停数、炸板率、成交额。
- 筛选条件：涨停池、强势股、连板、竞价强、题材热、风险过滤。

主体区域：

- 左侧：股票评分表格，占 60%-70% 宽度。
- 右侧：TOP 5 因子雷达图、板块热度排行、风险提示。
- 下方：强势股/涨停股横向卡片流，类似第二张图。

### 4.3 股票卡片

卡片字段：

- 排名、名称、代码。
- 总分，使用醒目的红色数字。
- 标签：板块、题材、推荐等级。
- 收盘价/最新价、涨跌幅、量比。
- 简短推荐理由。
- 如果是涨停股，显示“首封时间、连板数、炸板次数、封单额”。

视觉规则：

- S/A 级卡片左边框用红色或橙色。
- 普通观察卡片使用浅灰边框。
- 风险卡片使用淡黄色/灰色提示。

### 4.4 个股详情页

包含：

- 基本信息、实时行情、综合评分。
- 因子雷达图。
- 分时/K 线。
- 所属题材和板块链路。
- 涨停生态详情。
- 资金流向。
- LLM 生成的推荐理由、风险提示和复盘摘要。
- 历史评分曲线。

## 5. 后端模块划分

```text
backend/
  app/
    api/
      routes/
        stocks.py
        rankings.py
        sectors.py
        analysis.py
    core/
      config.py
      logging.py
      database.py
      redis.py
    models/
      stock.py
      market_data.py
      score.py
      analysis.py
    schemas/
    services/
      data_provider/
      scoring/
      llm/
      ranking_service.py
    jobs/
      sync_market_data.py
      calculate_scores.py
      generate_analysis.py
    tests/
```

## 6. 前端模块划分

```text
frontend/
  app/
    page.tsx
    stocks/[code]/page.tsx
    rankings/page.tsx
  components/
    market/
      MarketHeader.tsx
      FilterBar.tsx
      StockRankingTable.tsx
      FactorRadar.tsx
      HotStockCards.tsx
      SectorHeatList.tsx
    ui/
  lib/
    api.ts
    format.ts
    constants.ts
  stores/
```

## 7. API 草案

```text
GET /api/market/overview?date=YYYY-MM-DD
GET /api/rankings?date=YYYY-MM-DD&pool=limit_up&min_score=70
GET /api/stocks/{code}
GET /api/stocks/{code}/scores?date=YYYY-MM-DD
GET /api/sectors/hot?date=YYYY-MM-DD
POST /api/analysis/stocks/{code}/generate
POST /api/jobs/sync-market-data
POST /api/jobs/calculate-scores
```

## 8. Docker Compose 服务

```yaml
services:
  backend:
    build: ./backend
    ports:
      - "8000:8000"
    env_file:
      - .env
    volumes:
      - ./data:/app/data

  worker:
    build: ./backend
    command: python -m app.jobs.worker
    env_file:
      - .env
    depends_on:
      - backend
    volumes:
      - ./data:/app/data
```

第一版只保留 `backend` 一个运行服务。前端通过 `scripts/build-static.ps1` 构建后复制到 `backend/static`，由 FastAPI 统一托管。等任务变多、同步变慢或需要更稳定的后台调度时，再拆出 `worker`。

SQLite 文件建议放在：

```text
data/bigapicker.sqlite3
```

## 9. Milestone 任务清单

### Milestone 1：项目骨架与本地部署

- 初始化 monorepo：`frontend`、`backend`、`docker-compose.yml`。
- 搭建 Next.js + Tailwind + shadcn/ui。
- 搭建 FastAPI + SQLite。
- 增加 `.env.example`。
- 完成 Docker Compose 本地启动。

验收标准：

- `docker compose up` 后可访问前端首页和后端 `/docs`。

### Milestone 2：静态原型页面

- 按参考图完成首页工作台布局。
- 实现股票评分表格。
- 实现 TOP 5 因子雷达图。
- 实现强势股/涨停股卡片流。
- 使用 mock 数据验证视觉效果。

验收标准：

- 首页第一屏能清晰展示榜单、雷达图、卡片流。
- 移动端至少能正常查看核心数据，不发生文本重叠。

### Milestone 3：数据模型与基础 API

- 建立股票、行情、板块、题材、评分、LLM 分析表。
- 实现排行榜、市场概览、板块热度 API。
- 前端从 API 获取数据，替换 mock 数据。

验收标准：

- 前端榜单、雷达图、卡片均来自后端 API。

### Milestone 4：数据源接入

- 接入第一个行情数据源，例如 AkShare 或 Tushare。
- 拉取交易日涨停池、实时行情、板块数据。
- 增加数据同步任务和错误日志。
- 增加数据源适配层，方便后续替换。

验收标准：

- 指定交易日能同步候选股票和基础行情。

### Milestone 5：评分引擎

- 实现竞价抢筹、题材发酵、涨停生态、量价关系、板块强度、资金行为因子。
- 实现可配置权重。
- 实现风险扣分。
- 保存每日评分结果。

验收标准：

- 每只候选股都有总分、因子分、推荐等级和排名。

### Milestone 6：LLM 分析

- 封装大模型调用服务。
- 根据评分因子、行情、题材生成个股摘要。
- 增加风险提示。
- 增加缓存与落库，避免重复生成。

验收标准：

- 个股卡片和详情页能展示模型生成的简短推荐理由。

### Milestone 7：个股详情页

- 实现详情页路由。
- 展示评分拆解、因子雷达、K 线/分时、题材链路、资金流向、模型分析。

验收标准：

- 从排行榜点击股票可进入详情页。

### Milestone 8：交易日自动任务与监控

- 根据 A 股交易时间配置定时同步。
- 盘前、盘中、盘后执行不同任务。
- 增加任务状态页或日志 API。
- 增加失败重试和告警预留。

验收标准：

- 交易日自动更新排行榜，非交易日不误触发实时任务。

### Milestone 9：生产化

- 增加鉴权。
- 增加基础测试。
- 增加 Nginx 配置。
- 增加备份策略。
- 增加部署文档。
- 根据实际使用量决定是否升级到 PostgreSQL + Redis。

验收标准：

- 可在服务器通过 Docker Compose 部署并长期运行。

## 10. 初始开发顺序建议

1. 先做静态原型页面，确保视觉和信息密度符合预期。
2. 再做后端数据模型和 mock API。
3. 接入真实数据源。
4. 实现评分引擎。
5. 最后接入大模型和自动任务。

这样可以最快看到网站雏形，也能在数据源和评分策略尚未完全确定时继续推进前端体验。

## 11. 数据源与 GPT 接入补充

### 11.1 A 股数据源选择

第一版建议采用“主数据源 + 备用数据源 + 可升级商业源”的方式，不把系统绑死在某一个 API 上。

#### 推荐优先级

| 优先级 | 数据源 | 适合用途 | 优点 | 注意事项 |
| --- | --- | --- | --- | --- |
| P0 | AkShare | MVP 主数据源：行情、涨停池、板块、题材、资金流等 | Python 生态友好，覆盖财经数据广，适合快速开发 | 多数数据来自公开网页或公开接口，字段和可用性可能变化，需要做异常兜底 |
| P1 | Tushare Pro | 更稳定的股票基础信息、日线、财务、行情补充 | API 规范，适合后续稳定化 | 需要 token，部分接口有积分/权限要求 |
| P1 | BaoStock | 历史 K 线、基础 A 股历史数据备用 | 免费、轻量、无需复杂部署 | 更适合作为历史数据补充，不适合作为涨停/题材实时主源 |
| P2 | 聚宽 JQData | 专业量化数据、因子、分钟数据、竞价数据 | 数据体系完整，适合后续进阶 | 需要账号和相应服务权限 |
| P3 | Wind / Choice / iFinD | 正式生产级金融数据 | 稳定、权威、字段丰富 | 费用高，个人 MVP 不建议一开始使用 |

#### MVP 数据源方案

第一版先实现 AkShare 适配器：

- 股票基础列表
- 实时行情
- 当日涨停池
- 板块行情
- 概念/题材数据
- 个股历史日 K
- 资金流数据，如果接口稳定可用

第二步再增加 BaoStock 作为历史 K 线备用源。

第三步再增加 Tushare Pro，用于补齐更规范的股票基础资料、交易日历、日行情和财务字段。

#### 数据源抽象

后端统一定义 `MarketDataProvider`，避免前端或评分引擎直接依赖某个库：

```python
class MarketDataProvider:
    def get_stock_list(self): ...
    def get_trading_calendar(self, start_date: str, end_date: str): ...
    def get_realtime_quotes(self): ...
    def get_limit_up_pool(self, trade_date: str): ...
    def get_sector_boards(self, trade_date: str): ...
    def get_concepts(self, trade_date: str): ...
    def get_daily_bars(self, code: str, start_date: str, end_date: str): ...
    def get_money_flow(self, trade_date: str): ...
```

建议实现：

```text
backend/app/services/data_provider/
  base.py
  akshare_provider.py
  baostock_provider.py
  tushare_provider.py
  normalizer.py
```

`normalizer.py` 负责把不同数据源字段统一成系统内部字段，例如：

- 股票代码统一为 `000001.SZ`、`600000.SH`
- 日期统一为 `YYYY-MM-DD`
- 金额统一为元或万元，字段名必须标注单位
- 涨跌幅统一为百分比数值，例如 `10.01`
- 缺失数据统一转为 `None`

#### 数据源合规提醒

- 不要把公开网页接口当作高频生产服务压测。
- 对外部署或商业使用前，需要确认数据源授权。
- 本项目自用 MVP 可以先低频同步和本地缓存，减少对上游接口压力。

### 11.2 GPT 接入方案

计划优先使用 ChatGPT Plus OAuth 接入，参考 Hermes / OpenClaw 的 `openai-codex` provider 思路：通过 Codex/ChatGPT 订阅 OAuth 登录，把 GPT 能力接入系统，而不是第一版就使用 OpenAI Platform API Key 计费。

#### 接入路线

| 路线 | 用途 | 优先级 | 说明 |
| --- | --- | --- | --- |
| ChatGPT Plus OAuth / Codex OAuth | 自用 MVP 主方案 | P0 | 参考 Hermes / OpenClaw，通过设备码或浏览器 OAuth 登录，后端保存 token/profile |
| OpenAI API Key | 备用方案 | P1 | OAuth 不稳定、部署到无交互服务器、或需要正式生产化时启用 |
| OpenAI 兼容网关 | 后续可选 | P2 | 用于接入其他兼容 OpenAI SDK 的模型服务 |

#### ChatGPT Plus OAuth 设计

后端增加 `CodexOAuthProvider`，职责是：

- 启动 OAuth 登录流程。
- 提示用户打开授权链接或输入设备码。
- 接收并保存 access token / refresh token / profile。
- 在 token 过期时自动刷新。
- 为 `LLMService` 提供统一的模型调用接口。

建议配置：

```env
LLM_PROVIDER=codex_oauth
CODEX_OAUTH_PROFILE=default
CODEX_OAUTH_TOKEN_PATH=/app/data/auth/codex-oauth.json
GPT_MODEL=gpt-5.5
GPT_ANALYSIS_MODEL=gpt-5.5
GPT_REVIEW_MODEL=gpt-5.5
```

API Key 兜底配置：

```env
OPENAI_API_KEY=
OPENAI_BASE_URL=https://api.openai.com/v1
OPENAI_MODEL=gpt-5.5
```

#### OAuth Token 存储

- token 文件放在 `data/auth/`，随 SQLite 一起持久化。
- `data/auth/*.json` 必须加入 `.gitignore`。
- 前端不接触 token。
- 后端日志不得打印 access token、refresh token、authorization code。
- 提供“重新登录/清除授权”命令或接口。

建议目录：

```text
backend/app/services/llm/
  service.py
  prompts.py
  schemas.py
  providers/
    base.py
    codex_oauth_provider.py
    openai_api_provider.py
```

#### 兼容风险

ChatGPT Plus OAuth / Codex OAuth 更适合个人自用工具。它和官方 Platform API Key 的稳定性、限额、生产支持方式不同，需要隔离在 provider 层，避免以后切换时重写业务逻辑。

第一版可以优先实现 OAuth，但必须保留 API Key provider 的接口设计，方便后续一键切换。

#### 后端封装

```text
backend/app/services/llm/
  service.py
  prompts.py
  schemas.py
```

`LLMService` 提供：

- `generate_stock_analysis(stock_code, trade_date)`
- `generate_sector_review(sector_name, trade_date)`
- `generate_daily_review(trade_date)`
- `explain_score(stock_code, trade_date)`

#### 输出协议

无论底层是 ChatGPT Plus OAuth 还是 OpenAI API Key，业务层都只接收结构化 JSON，方便前端稳定展示和落库。

推荐输出结构：

```json
{
  "summary": "一句话摘要",
  "bullish_points": ["强势点 1", "强势点 2"],
  "risk_points": ["风险点 1", "风险点 2"],
  "concept_chain": ["题材", "板块", "催化"],
  "score_explanation": "为什么得到当前评分",
  "confidence": 0.72,
  "disclaimer": "仅为量化辅助分析，不构成投资建议"
}
```

#### Prompt 输入原则

给 GPT 的输入只放系统已有的结构化数据，不让模型凭空判断：

- 股票基础信息
- 当日行情
- 涨停生态字段
- 因子分和总分
- 所属板块/题材
- 新闻或公告摘要，如果已有
- 近期历史行情摘要

GPT 的职责：

- 解释评分结果
- 总结题材逻辑
- 给出风险提示
- 生成便于阅读的摘要

GPT 不负责：

- 直接决定买入/卖出
- 编造不存在的新闻
- 绕过评分规则单独推荐股票

#### 调用与缓存

- 同一股票、同一交易日、同一分析类型只生成一次。
- 生成结果写入 `llm_analyses` 表。
- 前端展示缓存结果，必要时提供“重新生成”按钮。
- 保存 prompt 输入摘要和模型名，方便复盘。

#### API 设计

```text
GET  /api/stocks/{code}/analysis?date=YYYY-MM-DD
POST /api/stocks/{code}/analysis/generate
POST /api/analysis/daily-review/generate
POST /api/analysis/sector-review/generate
```

### 11.3 调研参考

- AkShare: https://github.com/akfamily/akshare
- AkShare 股票数据文档: https://github.com/akfamily/akshare/blob/main/docs/data/stock/stock.md
- Tushare Pro: https://tushare.pro
- BaoStock: https://baostock.com
- BaoStock PyPI: https://pypi.org/project/baostock/
- 聚宽数据: https://www.joinquant.com/data
- OpenAI Responses API: https://platform.openai.com/docs/api-reference/responses/create
- OpenAI 模型列表: https://platform.openai.com/docs/models
- OpenAI Structured Outputs: https://platform.openai.com/docs/guides/structured-outputs

## 12. 任务清单

详细任务清单已拆分到 [TASKS.md](./TASKS.md)。
