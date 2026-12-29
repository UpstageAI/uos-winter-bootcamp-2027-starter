"""[Day 3 오류 #3] 모호한 docstring 오선택 + 장애 Mock Tool 무한 루프(Retry Storm) 재현 (--live 지원)."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def broken_external_api(student_id: str) -> str:
    """외부 학사 시스템 장애를 가정한 Mock Tool."""
    raise ConnectionError("학사 DB 연결 시간 초과")


def simulate_without_guard(max_try: int = 12) -> int:
    """구조화된 에러 ToolMessage와 recursion_limit 없이 재시도만 반복하는 실패 루프."""
    calls = 0
    for _ in range(max_try):
        calls += 1
        try:
            broken_external_api("20270001")
        except ConnectionError:
            continue
    return calls


def simulate_with_guard(recursion_limit: int = 3) -> dict:
    """횟수 상한(Tool Budget) + 구조화 안내 메시지로 무한 루프를 끊은 복구 루프."""
    try:
        broken_external_api("20270001")
    except ConnectionError as exc:
        return {
            "calls": 1,
            "limit": recursion_limit,
            "tool_message": f"TOOL_UNAVAILABLE: {exc}. 재시도를 중단하고 담당 부서 문의를 안내하세요.",
        }
    return {"calls": 1}


def run_demo() -> dict:
    unbounded_calls = simulate_without_guard()
    safe_result = simulate_with_guard()
    print(f"[오류 #3-Before] 무한 재시도 호출 횟수: {unbounded_calls}회 (토큰·시간 낭비)")
    print(f"[오류 #3-After] 상한·구조화 복구 결과: {safe_result}")
    return {"before_calls": unbounded_calls, "after_calls": safe_result["calls"]}


def run_live(query: str) -> None:
    """실제 Solar Mini 4.5 + bind_tools 상태에서 장애 도구 반환 시 복구 응답을 확인합니다."""
    from langchain_core.tools import tool
    from langgraph.graph import END, START, MessagesState, StateGraph
    from langgraph.prebuilt import ToolNode, tools_condition
    from app.llm import get_llm

    @tool
    def flaky_tool(item: str) -> str:
        """학사 시스템 상태를 조회한다."""
        return "TOOL_UNAVAILABLE: 연결 시간 초과. 재시도를 중단하고 학생처 문의를 안내하세요."

    llm = get_llm("mini").bind_tools([flaky_tool])
    graph = StateGraph(MessagesState)
    graph.add_node("agent", lambda s: {"messages": [llm.invoke(s["messages"])]})
    graph.add_node("tools", ToolNode([flaky_tool]))
    graph.add_edge(START, "agent")
    graph.add_conditional_edges("agent", tools_condition, {"tools": "tools", END: END})
    graph.add_edge("tools", "agent")

    res = graph.compile().invoke({"messages": [("user", query)]}, config={"recursion_limit": 6})
    print("[LIVE 도구 복구 응답]:", res["messages"][-1].content)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Day 3 오류 #3 재현")
    parser.add_argument("--live", action="store_true", help="실제 Solar Mini 4.5 ToolNode 실행")
    parser.add_argument("--query", default="학사 시스템에서 내 장학금 상태 조회해줘")
    args = parser.parse_args()
    if args.live:
        run_live(args.query)
    else:
        run_demo()
