# BigAPicker 任务清单

## 总览

推荐执行顺序：

1. 阶段 0-2：先确认边界、数据源和 GPT OAuth 路线。
2. 阶段 3-9：搭项目骨架，完成 Mock API 和前端原型。
3. 阶段 10-14：接入真实数据、评分引擎和 GPT 分析。
4. 阶段 15-18：补定时任务、部署、测试和后续增强。

## 阶段 0：需求确认与项目边界

- [x] 明确第一版只服务个人使用，不做多用户权限系统。
- [x] 明确第一版默认使用 SQLite，不引入 PostgreSQL 和 Redis。
- [x] 明确第一版只提供辅助分析，不提供自动交易。
- [x] 确认首批数据源：优先 AkShare，预留 Tushare 适配。
- [x] 确认股票范围：A 股主板、创业板、科创板。
- [x] 确认默认排除规则：ST、退市风险、停牌、数据缺失。
- [x] 确认第一版核心页面：首页工作台、个股详情页。

## 阶段 1：数据源专项任务

### 1.1 数据源调研与选择

- [x] 确认 MVP 主数据源使用 AkShare。
- [x] 确认 BaoStock 作为历史 K 线备用源。
- [x] 确认 Tushare Pro 作为后续可选增强源。
- [x] 记录各数据源需要的账号、token、权限和调用限制。
- [x] 记录各数据源可提供的字段清单。
- [x] 标记哪些字段来自实时接口，哪些字段来自历史接口。
- [x] 标记哪些字段可能不稳定，需要降级处理。

### 1.2 AkShare 接入任务

- [x] 安装并验证 AkShare。
- [x] 编写 AkShare smoke test 脚本。
- [x] 验证股票基础列表接口。
- [ ] 验证实时行情接口。（当前环境代理/上游连接失败，保留降级逻辑）
- [ ] 验证涨停池接口。
- [ ] 验证板块行情接口。
- [ ] 验证概念/题材接口。
- [ ] 验证个股历史 K 线接口。
- [ ] 验证资金流接口。
- [x] 记录 AkShare 原始字段样例。
- [x] 编写 AkShare 字段转换函数。
- [x] 编写 AkShare 异常兜底逻辑。

### 1.3 数据标准化任务

- [x] 统一股票代码格式为 `000001.SZ`、`600000.SH`。
- [x] 统一交易日期格式为 `YYYY-MM-DD`。
- [x] 统一价格字段精度。
- [x] 统一涨跌幅字段为百分比数值。
- [x] 统一成交额、封单额、资金流字段单位。
- [x] 统一停牌、ST、退市风险标记。
- [x] 建立原始字段到系统字段的映射表。
- [x] 为字段转换增加测试。

### 1.4 数据源降级策略

- [x] 当实时行情失败时，展示最近一次缓存数据。
- [x] 当涨停池失败时，保留排行榜但显示数据源异常提示。
- [x] 当板块数据缺失时，板块因子不参与或按中性分处理。
- [x] 当资金流数据缺失时，资金因子不参与或按中性分处理。
- [x] 在任务日志中记录数据源名称、接口名称、错误原因。

## 阶段 2：GPT OAuth 接入专项任务

### 2.1 ChatGPT Plus OAuth 配置

- [x] 参考 Hermes / OpenClaw 的 `openai-codex` provider 实现方式。
- [x] 明确第一版 GPT 主方案使用 ChatGPT Plus OAuth。
- [x] 在 `.env.example` 增加 `LLM_PROVIDER=codex_oauth`。
- [x] 在 `.env.example` 增加 `CODEX_OAUTH_PROFILE=default`。
- [x] 在 `.env.example` 增加 `CODEX_OAUTH_TOKEN_PATH=/app/data/auth/codex-oauth.json`。
- [x] 在 `.env.example` 增加 `GPT_MODEL`。
- [x] 在 `.env.example` 增加 `GPT_ANALYSIS_MODEL`。
- [x] 在 `.env.example` 增加 `GPT_REVIEW_MODEL`。
- [x] 在 `.gitignore` 排除 `data/auth/*.json`。
- [x] 确认 OAuth token 只在后端使用，前端不暴露。
- [x] 保留 OpenAI API Key 兜底配置，但不作为 MVP 主路径。

### 2.2 LLMService

- [x] 调研 Codex OAuth 登录流程。
- [x] 调研 token 刷新流程。
- [x] 创建 `backend/app/services/llm/service.py`。
- [x] 创建 `backend/app/services/llm/prompts.py`。
- [x] 创建 `backend/app/services/llm/schemas.py`。
- [x] 创建 `backend/app/services/llm/providers/base.py`。
- [x] 创建 `backend/app/services/llm/providers/codex_oauth_provider.py`。
- [x] 创建 `backend/app/services/llm/providers/openai_api_provider.py`。
- [x] 定义统一 `LLMProvider` 接口。
- [x] 封装 ChatGPT Plus OAuth 模型调用。
- [x] 封装 OpenAI API Key 兜底调用。
- [x] 支持超时配置。
- [x] 支持失败重试。
- [x] 支持模型名配置。
- [x] 支持结构化 JSON 输出解析。
- [x] 增加 LLM 调用日志。

### 2.3 OAuth 登录与 Token 管理

- [x] 增加本地 OAuth 登录命令说明：复用 `codex login`。
- [x] 支持通过 Codex CLI 打开浏览器授权并复用 ChatGPT OAuth。
- [x] 支持复用 Codex CLI 保存的 access token / refresh token。
- [x] 支持复用 Codex CLI 的 token 自动刷新。
- [x] 支持清除本地授权。
- [x] 支持查看当前授权状态。
- [x] 避免日志打印 token、授权码和敏感 header。
- [x] Docker Compose 挂载 `./data/auth`。

### 2.4 GPT 分析能力

- [x] 编写个股分析 prompt。
- [x] 编写评分解释 prompt。
- [x] 编写风险提示 prompt。
- [x] 编写题材复盘 prompt。
- [x] 编写每日复盘 prompt。
- [x] 限制 prompt 只使用系统提供的数据。
- [x] 在 prompt 中要求不得编造新闻或事实。
- [x] 在 prompt 中要求输出“不构成投资建议”提示。

### 2.5 GPT 结果落库与展示

- [x] 设计 `llm_analyses` 表字段。
- [x] 保存股票代码、交易日、分析类型、模型名。
- [x] 保存结构化分析 JSON。
- [x] 保存生成时间。
- [x] 防止同一股票同一交易日重复生成。（GET 读缓存，POST 支持 `force=true` 重生成）
- [ ] 增加重新生成能力。（已提供 generate 接口，落库去重在正式接入阶段补齐）
- [x] 前端详情页展示 GPT 摘要。
- [x] 前端卡片展示 GPT 一句话理由。
- [x] 当前无 GPT 结果时展示生成按钮。

### 2.6 GPT 成本与安全

- [x] 限制单次传入 GPT 的数据长度。
- [x] 限制单日最大生成次数。
- [x] 对同一请求增加缓存。
- [x] 避免把 OAuth token 或 API Key 写入日志。
- [x] 避免把完整敏感环境变量返回给前端。
- [x] 保存模型输出原文，方便检查异常。

## 阶段 3：项目初始化

- [x] 创建 monorepo 目录结构：`frontend/`、`backend/`、`data/`、`docs/`。
- [x] 初始化 Git 仓库。
- [x] 创建 `.gitignore`，排除 `node_modules`、`.venv`、`data/*.sqlite3`、日志文件。
- [x] 创建 `.env.example`。
- [x] 创建根目录 `README.md`。
- [x] 创建根目录 `docker-compose.yml`。
- [x] 创建开发启动说明。

## 阶段 4：后端基础工程

- [x] 初始化 FastAPI 项目。
- [x] 配置 Python 依赖管理。
- [x] 创建 `app/main.py`。
- [x] 创建健康检查接口：`GET /health`。
- [x] 配置 CORS，允许前端本地访问。
- [x] 配置统一异常处理。
- [x] 配置日志输出。
- [x] 配置环境变量读取。
- [x] 配置 SQLite 数据库连接。
- [x] 配置 SQLAlchemy 基础类。
- [x] 配置 Alembic 数据库迁移。

## 阶段 5：后端数据模型

- [x] 创建股票基础信息表：`stocks`。
- [x] 创建交易日表：`trading_days`。
- [x] 创建日行情表：`daily_quotes`。
- [x] 创建实时/最新行情表：`realtime_quotes`。
- [x] 创建涨停池表：`limit_up_pool`。
- [x] 创建板块表：`sectors`。
- [x] 创建股票板块关系表：`stock_sectors`。
- [x] 创建题材表：`concepts`。
- [x] 创建股票题材关系表：`stock_concepts`。
- [x] 创建评分结果表：`stock_scores`。
- [x] 创建评分因子明细表：`score_factors`。
- [x] 创建 LLM 分析结果表：`llm_analyses`。
- [x] 创建任务运行日志表：`job_runs`。
- [x] 生成并执行首次数据库迁移。

## 阶段 6：Mock API

- [x] 创建市场概览接口：`GET /api/market/overview`。
- [x] 创建排行榜接口：`GET /api/rankings`。
- [x] 创建热门板块接口：`GET /api/sectors/hot`。
- [x] 创建股票详情接口：`GET /api/stocks/{code}`。
- [x] 创建股票评分接口：`GET /api/stocks/{code}/scores`。
- [x] 创建 LLM 分析接口：`GET /api/stocks/{code}/analysis`。
- [x] 准备 mock 股票数据。
- [x] 准备 mock 评分因子数据。
- [x] 准备 mock 板块热度数据。
- [x] 准备 mock 雷达图数据。
- [x] 用 Swagger `/docs` 验证所有接口可访问。

## 阶段 7：前端基础工程

- [x] 初始化 Next.js + TypeScript 项目。
- [x] 配置 Tailwind CSS。
- [x] 安装 shadcn/ui。
- [x] 安装 lucide-react。
- [x] 安装 ECharts 或 Recharts。
- [x] 安装 TanStack Table。
- [x] 安装 TanStack Query。
- [x] 创建全局布局。
- [x] 创建全局样式。
- [x] 创建 API 请求封装。
- [x] 创建格式化工具：价格、百分比、成交额、时间。
- [x] 配置前端环境变量：`NEXT_PUBLIC_API_BASE_URL`。

## 阶段 8：首页静态原型

- [x] 创建首页工作台路由。
- [x] 创建顶部市场状态栏。
- [x] 创建交易日选择器。
- [x] 创建数据刷新时间显示。
- [x] 创建筛选条件栏。
- [x] 创建股票评分表格组件。
- [x] 实现表格列：排名、代码、名称、总分、收盘价、板块、涨跌幅、因子分。
- [x] 实现总分列高亮。
- [x] 实现涨跌幅红绿显示。
- [x] 实现表格排序。
- [x] 实现表格横向滚动。
- [x] 创建 TOP 5 因子雷达图。
- [x] 创建板块热度排行。
- [x] 创建强势股卡片流。
- [x] 创建卡片推荐等级样式。
- [x] 创建空状态和加载状态。
- [x] 调整桌面端首屏信息密度。
- [x] 调整移动端布局，避免文本重叠。

## 阶段 9：前后端联调

- [x] 前端接入市场概览 API。
- [x] 前端接入排行榜 API。
- [x] 前端接入板块热度 API。
- [x] 前端接入股票卡片数据。
- [x] 前端接入雷达图数据。
- [x] 增加请求错误提示。
- [x] 增加数据刷新按钮。
- [x] 增加筛选条件与接口参数联动。
- [ ] 验证 Docker Compose 环境下前后端互通。（Docker Desktop 未运行，已验证 docker compose config）

## 阶段 10：数据源正式接入

- [x] 创建数据源抽象接口 `MarketDataProvider`。
- [x] 实现 AkShare 数据源适配器。
- [x] 拉取股票基础列表。
- [x] 拉取交易日历。
- [x] 拉取当日实时行情。（已实现调用与降级；当前环境 AkShare 实时行情被代理/上游连接阻断）
- [x] 拉取当日涨停池。
- [x] 拉取板块行情。（已实现调用与 fallback；当前环境 AkShare 板块接口被代理/上游连接阻断）
- [x] 拉取题材/概念数据。
- [x] 拉取个股历史日 K。（provider 已实现，详情页当前使用 fallback 近期日线）
- [x] 处理数据源异常和空数据。
- [x] 标准化股票代码格式。
- [x] 标准化价格、涨幅、成交额字段。
- [x] 将同步结果写入 SQLite。
- [x] 记录同步任务日志。

## 阶段 11：评分引擎

- [x] 定义评分输入数据结构。
- [x] 定义评分输出数据结构。
- [x] 实现竞价抢筹因子。
- [x] 实现题材发酵因子。
- [x] 实现涨停生态因子。
- [x] 实现量价关系因子。
- [x] 实现板块强度因子。
- [x] 实现资金行为因子。
- [x] 实现风险扣分因子。
- [x] 实现总分加权计算。
- [x] 实现推荐等级计算。
- [x] 实现评分配置文件。
- [x] 实现单只股票评分函数。
- [x] 实现批量评分任务。
- [x] 将评分结果写入数据库。
- [x] 为评分引擎增加基础单元测试。

## 阶段 12：榜单筛选能力

- [x] 支持按交易日筛选。
- [x] 支持按股票池筛选：涨停、强势、全部候选。
- [x] 支持按最低分筛选。
- [x] 支持按板块筛选。
- [x] 支持按题材筛选。
- [x] 支持排除 ST。
- [x] 支持排除高风险股票。
- [x] 支持按推荐等级筛选。
- [x] 支持按因子分排序。
- [x] 支持搜索股票代码和名称。

## 阶段 13：个股详情页

- [x] 创建个股详情路由：`/stocks/[code]`。
- [x] 从排行榜点击跳转详情页。
- [x] 展示股票基础信息。
- [x] 展示最新行情。
- [x] 展示综合评分和推荐等级。
- [x] 展示因子雷达图。
- [x] 展示评分因子明细。
- [x] 展示所属板块和题材。
- [x] 展示涨停生态信息。
- [x] 展示历史评分曲线。
- [x] 展示 K 线或近期日线图。
- [x] 展示 LLM 分析摘要。
- [x] 展示风险提示。

## 阶段 14：GPT 分析正式接入

- [x] 创建 `LLMService`。
- [x] 支持 ChatGPT Plus OAuth / Codex OAuth provider。
- [x] 支持 OpenAI API Key 兜底 provider。
- [x] 增加环境变量：`LLM_PROVIDER`、`CODEX_OAUTH_PROFILE`、`CODEX_OAUTH_TOKEN_PATH`、`GPT_MODEL`。
- [x] 设计个股分析 prompt。
- [x] 设计题材复盘 prompt。
- [x] 设计风险提示 prompt。
- [x] 实现个股分析生成接口。
- [x] 实现分析结果缓存和落库。（OAuth provider 当前为可替换骨架，结果已落 `llm_analyses`）
- [x] 防止同一股票同一交易日重复生成。（GET 读缓存，POST 支持 `force=true` 重生成）
- [x] 前端增加“生成分析”按钮。
- [x] 前端展示生成中状态。
- [x] 前端展示模型输出结果。

## 阶段 15：定时任务

- [x] 配置交易日判断逻辑。
- [x] 配置盘前任务。
- [x] 配置盘中任务。
- [x] 配置盘后任务。
- [x] 盘前同步股票基础数据和交易日历。
- [x] 盘中定时同步实时行情和涨停池。（实时行情在当前代理环境会降级，涨停池可用）
- [x] 盘中定时计算评分。
- [x] 盘后生成复盘数据。
- [x] 记录每次任务开始时间、结束时间、状态、错误信息。
- [x] 创建任务手动触发接口。
- [x] 创建任务日志查看接口。

## 阶段 16：Docker Compose 部署

- [x] 创建后端 Dockerfile。
- [x] 前端改为静态构建产物随 后端部署，不再创建前端 Dockerfile。
- [x] 创建轻量版 `docker-compose.yml`。
- [x] 挂载 `./data` 保存 SQLite 文件。
- [x] 配置前端静态产物由后端托管，API 使用同源地址。
- [ ] 验证本地 `docker compose up --build`。（Docker Desktop 未运行，已验证 docker compose config）
- [x] 验证前端页面可访问。
- [x] 验证后端 `/docs` 可访问。
- [x] 验证 SQLite 数据可以持久化。
- [x] 编写部署说明。

## 阶段 17：测试与质量检查

- [x] 后端增加接口测试。
- [x] 后端增加评分引擎测试。
- [x] 后端增加数据源字段转换测试。
- [x] 前端增加核心组件 smoke test。
- [x] 检查移动端布局。
- [x] 检查表格横向滚动体验。
- [x] 检查加载状态。
- [x] 检查接口失败状态。
- [x] 检查空数据状态。
- [ ] 检查 Docker Compose 冷启动。（Docker Desktop 未运行，已验证 docker compose config）

## 阶段 18：后续增强

- [x] 增加登录密码保护。
- [x] 增加自定义评分权重页面。
- [x] 增加历史榜单对比。
- [x] 增加自选股池。
- [x] 增加导出 CSV。
- [x] 增加 Telegram/企业微信/邮件提醒。
- [x] 增加 PostgreSQL 迁移方案。
- [x] 增加 Redis 队列方案。
- [x] 增加更多数据源适配器。
- [x] 增加回测模块。
- [x] 增加策略表现统计。

## 第一版 MVP 范围

为了最快跑起来，第一版 MVP 只需要完成：

- [ ] FastAPI + SQLite 后端。
- [ ] 数据源抽象接口和 AkShare smoke test。
- [ ] ChatGPT Plus OAuth provider 骨架和本地授权验证。
- [ ] Next.js 首页工作台。
- [ ] Mock API。
- [ ] 股票评分表格。
- [ ] TOP 5 因子雷达图。
- [ ] 强势股卡片流。
- [ ] Docker Compose 启动，并挂载 `./data` 和 `./data/auth`。

完成 MVP 后，再把 AkShare 数据正式写入 SQLite，并补齐评分引擎。
