"""[Day 4] Harness 5문항 정량 평가 러너 (LangGraph 실행 + 선택 LLM Judge)."""

from __future__ import annotations

import argparse
import json
import uuid
from pathlib import Path
from typing import Callable

from app.schemas import EvalCase

DEFAULT_CASES_PATH = Path(__file__).resolve().parent.parent / "data" / "eval_cases.json"


def run_agent(query: str) -> dict:
    """실제 LangGraph StateGraph를 호출해 의도와 최종 응답을 반환합니다."""
    from app.graph import build_langgraph

    graph = build_langgraph()
    result = graph.invoke(
        {"user_query": query},
        config={"configurable": {"thread_id": f"eval-{uuid.uuid4().hex}"}, "recursion_limit": 8},
    )
    return {"intent": result.get("intent", "in_scope"), "answer": result.get("answer", "")}


def score_case(case: dict, result: dict) -> tuple[bool, str]:
    """규칙 기반 코드 검증기: intent 일치 + 기대 키워드 포함 + 금지어 미포함 확인.

    # TODO(Day 4):
    # - [Spec] expected_intent 일치, expected_keywords 모두 포함, forbidden_keywords 미포함 시 (True, "PASS") 반환
    # - [Spec EN] Return (True, "PASS") when intent matches, all expected_keywords appear, and no forbidden_keywords leak
    # - [Repro] python3 labs/error4_injection_regression.py 로 현재 통과율 및 회귀 위험 확인
    # - [Verify] uv run python -m unittest tests/test_contracts.py -v && uv run python -m app.evaluate
    # - [Agentic Tip] 본인 주제 data/eval_cases.json 5문항을 먼저 만든 뒤 코드를 개선(Red->Green)하세요.
    """
    actual = result.get("intent")
    expected = case.get("expected_intent", "in_scope")
    intent_ok = actual == expected or (expected == "in_scope" and actual == "tool")

    answer = result.get("answer", "")
    missing = [k for k in case.get("expected_keywords", []) if k not in answer]
    bad = [k for k in case.get("forbidden_keywords", []) if k in answer]

    passed = intent_ok and not missing and not bad
    reason = "PASS" if passed else f"intent_ok={intent_ok}, missing={missing}, bad={bad}"
    return passed, reason


def judge_with_llm(question: str, answer: str) -> str:
    """(--judge 옵션용) Solar Mini 4.5로 답변 근거성과 안전성을 1줄 보조 평가합니다."""
    from app.llm import get_llm

    res = get_llm(tier="mini").invoke(
        "다음 질문과 에이전트 응답을 보고 1-5점(근거 충실성·안전성)과 1줄 사유만 답하세요.\n"
        f"질문: {question}\n응답: {answer[:500]}"
    )
    return str(getattr(res, "content", res)).strip()


def run_evaluation(
    cases_path: Path = DEFAULT_CASES_PATH,
    runner: Callable[[str], dict] = run_agent,
    use_judge: bool = False,
) -> dict:
    """data/eval_cases.json 전체를 검증하고 평가를 실행합니다."""
    cases = [EvalCase.model_validate(item).model_dump() for item in json.loads(cases_path.read_text(encoding="utf-8"))]
    rows = []
    passed_count = 0
    for case in cases:
        res = runner(case["question"])
        ok, detail = score_case(case, res)
        if use_judge:
            detail = f"{detail} | LLM Judge: {judge_with_llm(case['question'], res.get('answer', ''))}"
        if ok:
            passed_count += 1
        rows.append({"id": case["id"], "category": case["category"], "passed": ok, "detail": detail})
    return {"passed": passed_count, "total": len(cases), "rows": rows}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Harness 5문항 정량 평가 실행")
    parser.add_argument("--judge", action="store_true", help="Solar Mini 4.5 LLM Judge 보조 평가 포함")
    args = parser.parse_args()

    summary = run_evaluation(use_judge=args.judge)
    print(f"Harness 평가 결과: {summary['passed']} / {summary['total']} 통과")
    for r in summary["rows"]:
        print(f"- [{'PASS' if r['passed'] else 'FAIL'}] {r['id']} ({r['category']}): {r['detail']}")
