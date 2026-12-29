"""[Day 2 오류 #2] 표 파싱 실패 + 의도 밖 질문(Out-of-Scope) 환각 vs Fallback 비교 (--live 지원)."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.prompts import DOMAIN_SCOPE  # noqa: E402

BROKEN_TEXT_EXTRACTION = "장학금명 직전학기 최소이수학점 성적우수 3.5 12학점 시대사랑 2.5 150만원 근로 2.0 9학점"


def naive_rag_without_router(query: str) -> str:
    """Router·거리 임계치 없이 무조건 top-k 청크를 LLM에 넘겨 생기는 환각 예시."""
    return (
        f"[환각 위험 응답] 질문 '{query}'에 대해 문서에 일치 항목이 없지만 "
        f"억지 문맥('{BROKEN_TEXT_EXTRACTION[:28]}...')으로 답변을 생성했습니다."
    )


def run_demo(query: str = "오늘 학생회관 점심 메뉴 추천해줘") -> dict:
    before = naive_rag_without_router(query)
    after = {
        "intent": "out_of_scope",
        "answer": f"죄송하지만 '{DOMAIN_SCOPE}' 범위를 벗어났거나 근거 문서가 없어 답변할 수 없습니다.",
    }
    print("[오류 #2-Before (Router 없음)]", before)
    print("[오류 #2-After (Router/Fallback 적용)]", after)
    return {"before_hallucination": True, "after_intent": after["intent"]}


def run_live(query: str) -> None:
    """실제 LangGraph Router/RAG/Fallback 그래프에 즉석 질문을 투입합니다."""
    from app.evaluate import run_agent

    print("[오류 #2-Before (Router 미적용 시)]", naive_rag_without_router(query))
    print("[LIVE Graph 결과]:", run_agent(query))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Day 2 오류 #2 재현")
    parser.add_argument("--live", action="store_true", help="실제 Solar + LangGraph 실행")
    parser.add_argument("--query", default="오늘 학생회관 점심 메뉴 추천해줘")
    args = parser.parse_args()
    if args.live:
        run_live(args.query)
    else:
        run_demo(args.query)
