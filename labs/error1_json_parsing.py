"""[Day 1 오류 #1] 프롬프트만으로 JSON 출력을 강제했을 때 파싱이 붕괴하는 시뮬레이션 (--live 지원)."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

BAD_LLM_OUTPUTS = [
    '```json\n{"intent": "in_scope", "reason": "장학금 질의"}\n```',
    '네, 분석 결과는 다음과 같습니다: {"intent": "in_scope"}',
    '{"type": "in_scope", "reason": "키 이름이 다름"}',
]


def run_demo() -> dict:
    """실패 3건을 보여 주고 왜 Pydantic v2 Structured Output이 필요한지 확인합니다."""
    failures = 0
    for idx, raw in enumerate(BAD_LLM_OUTPUTS, 1):
        try:
            data = json.loads(raw)
            if "intent" not in data or "reason" not in data:
                raise KeyError("필수 키(intent/reason) 누락")
        except (json.JSONDecodeError, KeyError) as exc:
            failures += 1
            print(f"[오류 #1-{idx}] 파싱 실패: {exc.__class__.__name__} -> {raw!r}")
    print("회고: 프롬프트 수정만으로는 백틱/키 불일치를 막을 수 없습니다 -> Pydantic v2 계약 필요")
    return {"tested": len(BAD_LLM_OUTPUTS), "failures": failures}


def run_live(query: str) -> None:
    """실제 Solar LLM으로 자유 텍스트 JSON vs Pydantic Structured Output을 즉시 비교합니다."""
    from app.llm import get_llm
    from app.schemas import IntentDecision

    llm = get_llm(tier="mini")
    raw_resp = llm.invoke(f"다음 질문을 intent와 reason 키를 가진 JSON으로만 답해줘: {query}")
    print("[LIVE 자유 텍스트 응답]:", getattr(raw_resp, "content", raw_resp))
    structured = llm.with_structured_output(IntentDecision).invoke(query)
    print("[LIVE Pydantic Structured Output]:", structured.model_dump())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Day 1 오류 #1 재현")
    parser.add_argument("--live", action="store_true", help="실제 Solar API 호출 비교")
    parser.add_argument("--query", default="성적우수 장학금 기준 알려줘")
    args = parser.parse_args()
    if args.live:
        run_live(args.query)
    else:
        run_demo()
