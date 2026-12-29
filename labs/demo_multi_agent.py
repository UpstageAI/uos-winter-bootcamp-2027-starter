"""[Day 3 오전 데모] Supervisor -> 전문 작업자(RAG/Tool) 다중 에이전트 위임 최소 예제."""

from __future__ import annotations

from typing import TypedDict


class TeamState(TypedDict, total=False):
    query: str
    worker: str
    output: str


def run_multi_agent_demo(query: str = "평점 3.7 장학금 자격 계산해줘") -> dict:
    """Supervisor 노드가 질문을 분석해 전문 Worker 노드로 라우팅하는 최소 구조를 보여 줍니다."""
    from langgraph.graph import END, START, StateGraph

    def supervisor_node(state: TeamState) -> dict:
        q = state.get("query", "")
        worker = "calc_worker" if any(k in q for k in ("계산", "평점", "학점")) else "doc_worker"
        return {"worker": worker}

    def calc_worker(state: TeamState) -> dict:
        return {"output": f"[계산 전문가 응답] '{state['query']}' 수치 검증 완료"}

    def doc_worker(state: TeamState) -> dict:
        return {"output": f"[문서 검색 전문가 응답] '{state['query']}' 공고 조항 확인 완료"}

    builder = StateGraph(TeamState)
    builder.add_node("supervisor", supervisor_node)
    builder.add_node("calc_worker", calc_worker)
    builder.add_node("doc_worker", doc_worker)
    builder.add_edge(START, "supervisor")
    builder.add_conditional_edges(
        "supervisor",
        lambda s: s["worker"],
        {"calc_worker": "calc_worker", "doc_worker": "doc_worker"},
    )
    builder.add_edge("calc_worker", END)
    builder.add_edge("doc_worker", END)

    result = builder.compile().invoke({"query": query})
    print("[Supervisor 분기 결과]:", result)
    return result


if __name__ == "__main__":
    run_multi_agent_demo()
