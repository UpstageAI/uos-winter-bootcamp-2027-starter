"""[Day 3 Adapt] 나만의 도구(my_custom_tool) 3케이스 TDD-lite 템플릿 (`tests/test_my_tool.py`).

Day 3 Adapt에서 AI 코딩 도구에 `app/tools.py` 구현을 시키기 전에
아래 3개 테스트(정상 / 잘못된·경계 입력 / 장애 폴백 또는 기준 미달)를 본인 주제로 먼저 고치고(Red),
구현 후 `uv run python -m unittest tests/test_my_tool.py -v` 통과(Green)를 확인하세요.
"""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tests._stubs import install_missing_stubs  # noqa: E402

install_missing_stubs()

from app.tools import my_custom_tool  # noqa: E402


def _call_tool(**kwargs) -> str:
    if hasattr(my_custom_tool, "invoke"):
        return my_custom_tool.invoke(kwargs)
    return my_custom_tool(**kwargs)


class MyCustomToolTest(unittest.TestCase):
    def test_normal_case(self):
        # TODO(Adapt): 내 도구의 정상 입력과 기대 응답 키워드로 교체하세요.
        result = _call_tool(gpa=3.8, credits=15)
        self.assertIn("자격 충족", result)

    def test_invalid_or_boundary_input(self):
        # TODO(Adapt): 음수, 빈 문자열, 범위 초과 등 잘못된·경계 입력 방어를 먼저 정의하세요.
        result = _call_tool(gpa=-1.0, credits=12)
        self.assertIn("입력 오류", result)

    def test_fallback_or_threshold(self):
        # TODO(Adapt): 기준 미달 분기 또는 외부 API 장애 시 TOOL_UNAVAILABLE 반환을 검증하세요.
        result = _call_tool(gpa=1.8, credits=9)
        self.assertIn("기준 미달", result)
        # [템플릿 B/C 외부 API 장애 모의 테스트 예시]
        # from unittest.mock import patch
        # with patch("httpx.get", side_effect=RuntimeError("timeout")):
        #     self.assertIn("TOOL_UNAVAILABLE", _call_tool(query="LangGraph"))


if __name__ == "__main__":
    unittest.main()
