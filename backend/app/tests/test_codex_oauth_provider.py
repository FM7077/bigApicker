import unittest

from app.services.llm.providers.codex_oauth_provider import _extract_json, _parse_payload


class CodexOAuthProviderTest(unittest.TestCase):
    def test_extracts_json_from_plain_response(self) -> None:
        result = _extract_json('{"summary":"ok","confidence":0.8}')

        self.assertEqual(result["summary"], "ok")
        self.assertEqual(result["confidence"], 0.8)

    def test_extracts_json_from_markdown_response(self) -> None:
        result = _extract_json(
            """```json
{"summary":"ok","bullish_points":["a"],"confidence":0.7}
```"""
        )

        self.assertEqual(result["summary"], "ok")
        self.assertEqual(result["bullish_points"], ["a"])

    def test_parse_payload_adds_safe_defaults(self) -> None:
        payload = _parse_payload('{"summary":"ok","score_explanation":"factor","confidence":0.6}')

        self.assertEqual(payload.summary, "ok")
        self.assertEqual(payload.disclaimer, "仅为量化辅助分析，不构成投资建议")
        self.assertEqual(payload.confidence, 0.6)


if __name__ == "__main__":
    unittest.main()
