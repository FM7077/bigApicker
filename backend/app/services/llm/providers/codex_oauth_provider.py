import asyncio
import json
import re
import shutil
import tempfile
from pathlib import Path
from typing import Any

from pydantic import ValidationError

from app.core.config import settings
from app.services.llm.providers.base import LLMProvider
from app.services.llm.schemas import LLMAnalysisPayload, LLMRequestContext


class CodexOAuthProvider(LLMProvider):
    name = "codex_oauth"

    def __init__(self, token_path: str | None = None) -> None:
        self.token_path = Path(token_path or settings.codex_oauth_token_path)
        self.cli_path = settings.codex_cli_path

    def status(self) -> dict:
        cli = _resolve_cli(self.cli_path)
        token_exists = self.token_path.exists()
        authorized = bool(cli)
        return {
            "provider": self.name,
            "authorized": authorized,
            "profile": settings.codex_oauth_profile,
            "token_path": str(self.token_path),
            "message": (
                "Codex CLI is available. Run a forced analysis to verify ChatGPT OAuth."
                if authorized
                else "Codex CLI not found. Install or configure CODEX_CLI_PATH, then run `codex login`."
            ),
            "cli_path": str(cli or self.cli_path),
            "token_detected": token_exists,
        }

    def build_login_instructions(self) -> dict:
        return {
            "provider": self.name,
            "profile": settings.codex_oauth_profile,
            "message": "Install Codex CLI, run `codex login`, choose ChatGPT OAuth, then restart the backend.",
            "token_path": str(self.token_path),
            "cli_path": self.cli_path,
        }

    def clear_token(self) -> None:
        if self.token_path.exists():
            self.token_path.unlink()

    async def generate_analysis(self, context: LLMRequestContext) -> LLMAnalysisPayload:
        cli = _resolve_cli(self.cli_path)
        if not cli:
            return _fallback_analysis(context, "Codex CLI not found. Set CODEX_CLI_PATH or install Codex CLI.")

        prompt = _build_prompt(context)
        output_path = Path(tempfile.gettempdir()) / f"bigapicker-codex-{id(context)}.json"
        command = _build_command(str(cli), str(output_path))

        try:
            process = await asyncio.create_subprocess_exec(
                *command,
                stdin=asyncio.subprocess.PIPE,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
            )
            stdout, stderr = await asyncio.wait_for(
                process.communicate(prompt.encode("utf-8")),
                timeout=settings.codex_cli_timeout_seconds,
            )
        except TimeoutError:
            return _fallback_analysis(context, "Codex CLI timed out while generating the analysis.")
        except OSError as exc:
            return _fallback_analysis(context, f"Codex CLI failed to start: {exc}")

        raw_output = _read_output(output_path) or stdout.decode("utf-8", errors="ignore")
        if process.returncode != 0:
            error = stderr.decode("utf-8", errors="ignore").strip() or raw_output.strip()
            return _fallback_analysis(context, f"Codex CLI returned an error: {error[:240]}")

        try:
            return _parse_payload(raw_output)
        except (ValueError, ValidationError) as exc:
            return _fallback_analysis(context, f"Codex CLI returned an unparsable response: {exc}")
        finally:
            output_path.unlink(missing_ok=True)


def _resolve_cli(cli_path: str) -> str | None:
    path = Path(cli_path)
    if path.exists():
        return str(path)
    return shutil.which(cli_path)


def _build_command(cli: str, output_path: str) -> list[str]:
    command = [
        cli,
        "exec",
        "--sandbox",
        settings.codex_cli_sandbox,
        "--ephemeral",
        "--skip-git-repo-check",
        "--color",
        "never",
        "--model",
        settings.gpt_analysis_model,
        "--output-last-message",
        output_path,
    ]
    if settings.codex_oauth_profile and settings.codex_oauth_profile != "default":
        command.extend(["--profile", settings.codex_oauth_profile])
    command.append("-")
    return command


def _build_prompt(context: LLMRequestContext) -> str:
    payload = context.model_dump()
    return (
        "你是一个A股涨停与强势股筛选系统里的量化复盘助手。"
        "请只基于输入的结构化数据做辅助分析，不要编造实时行情，不要给出买卖指令。\n\n"
        "只输出一个合法 JSON 对象，不要使用 Markdown，不要添加解释性前后缀。"
        "JSON 字段必须是：summary, bullish_points, risk_points, concept_chain, "
        "score_explanation, confidence, disclaimer。\n"
        "- summary: 中文一句话总结。\n"
        "- bullish_points: 2 到 5 条中文数组。\n"
        "- risk_points: 2 到 5 条中文数组。\n"
        "- concept_chain: 0 到 5 个题材/板块/催化词。\n"
        "- score_explanation: 中文说明评分来自哪些因子。\n"
        "- confidence: 0 到 1 的数字。\n"
        "- disclaimer: 固定写“仅为量化辅助分析，不构成投资建议”。\n\n"
        f"输入数据：\n{json.dumps(payload, ensure_ascii=False, indent=2)}"
    )


def _read_output(output_path: Path) -> str:
    if output_path.exists():
        return output_path.read_text(encoding="utf-8", errors="ignore").strip()
    return ""


def _parse_payload(raw_output: str) -> LLMAnalysisPayload:
    data = _extract_json(raw_output)
    normalized: dict[str, Any] = {
        "summary": str(data.get("summary") or ""),
        "bullish_points": _string_list(data.get("bullish_points")),
        "risk_points": _string_list(data.get("risk_points")),
        "concept_chain": _string_list(data.get("concept_chain")),
        "score_explanation": str(data.get("score_explanation") or ""),
        "confidence": data.get("confidence", 0.5),
        "disclaimer": str(data.get("disclaimer") or "仅为量化辅助分析，不构成投资建议"),
    }
    return LLMAnalysisPayload.model_validate(normalized)


def _extract_json(raw_output: str) -> dict[str, Any]:
    text = raw_output.strip()
    fenced = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", text, flags=re.DOTALL)
    if fenced:
        text = fenced.group(1)

    decoder = json.JSONDecoder()
    for index, char in enumerate(text):
        if char != "{":
            continue
        try:
            value, _ = decoder.raw_decode(text[index:])
        except json.JSONDecodeError:
            continue
        if isinstance(value, dict):
            return value
    raise ValueError("no JSON object found")


def _string_list(value: Any) -> list[str]:
    if value is None:
        return []
    if isinstance(value, list):
        return [str(item) for item in value if str(item).strip()]
    return [str(value)]


def _fallback_analysis(context: LLMRequestContext, note: str) -> LLMAnalysisPayload:
    stock_name = context.data.get("name") or context.data.get("code") or "候选股"
    concepts = context.data.get("concepts") or []
    analysis_names = {
        "stock": "个股",
        "score": "评分",
        "sector": "板块",
        "daily": "每日复盘",
    }
    kind = analysis_names.get(context.analysis_type, "分析")
    return LLMAnalysisPayload(
        summary=f"{stock_name} 当前{kind}已完成结构化整理，但 GPT OAuth 调用未返回正式内容。",
        bullish_points=["已完成评分数据整理", "可基于结构化因子生成解释"],
        risk_points=[note, "模型输出仅用于辅助阅读，不能替代交易决策"],
        concept_chain=list(concepts)[:3],
        score_explanation=json.dumps(context.data.get("factors", {}), ensure_ascii=False),
        confidence=0.35,
    )
