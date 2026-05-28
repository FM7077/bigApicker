# GPT OAuth 接入说明

## 当前路线

本项目使用 `codex_oauth` 作为默认 GPT 接入方式：后端不直接保存或刷新 ChatGPT OAuth token，而是调用本机已登录的 Codex CLI。

这样可以复用 Codex 官方登录状态，避免在业务代码里实现 Hermes/OpenClaw 类似的 token 交换、刷新和兼容逻辑。

## 本机接入步骤

1. 安装并确认 Codex CLI 可用：

```powershell
codex --version
```

2. 登录 ChatGPT OAuth：

```powershell
codex login
```

登录时选择 ChatGPT / Plus 账户路线。

3. 配置 `.env`：

```env
LLM_PROVIDER=codex_oauth
CODEX_CLI_PATH=codex
CODEX_CLI_TIMEOUT_SECONDS=120
CODEX_CLI_SANDBOX=read-only
GPT_ANALYSIS_MODEL=gpt-5.5
```

如果 `codex` 不在 PATH 中，把 `CODEX_CLI_PATH` 改成实际的 `codex.exe` 路径。

4. 启动后端后访问状态接口：

```text
GET /api/analysis/llm/status
```

`authorized=true` 表示后端找到了 Codex CLI。首次生成分析时，如果 CLI 尚未登录，会返回登录相关错误提示。

## 工作方式

后端在生成分析时会执行：

```powershell
codex exec --sandbox read-only --ephemeral --model <GPT_ANALYSIS_MODEL> -
```

模型只接收结构化行情、评分和题材数据，并被要求输出统一 JSON：

```json
{
  "summary": "一句话总结",
  "bullish_points": ["看多因素"],
  "risk_points": ["风险因素"],
  "concept_chain": ["题材", "板块", "催化"],
  "score_explanation": "评分解释",
  "confidence": 0.7,
  "disclaimer": "仅为量化辅助分析，不构成投资建议"
}
```

## Docker 注意事项

`codex_oauth` 依赖容器内能执行 `codex`，并且容器能读取 Codex 登录状态。当前 Dockerfile 没有内置 Codex CLI。

个人本机使用建议直接运行后端进程，复用主机上的 Codex 登录。若必须 Docker 部署，需要额外安装 Codex CLI，并把相关登录目录挂载到容器中；否则请改用 `openai_api` 路线。

## 安全边界

- Codex CLI 以 `read-only` 沙箱运行。
- 后端不会把 OAuth token 返回给前端。
- 生成内容仅用于辅助复盘和筛选，不构成投资建议。
