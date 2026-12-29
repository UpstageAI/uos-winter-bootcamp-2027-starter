"""[Day 2 오전 데모] LangGraph interrupt() + Command(resume=...) 사람 승인(HITL) 최소 예제."""

from __future__ import annotations

from typing import TypedDict


class ApprovalState(TypedDict, total=False):
    action: str
    approved: bool
    result: str


def run_hitl_demo() -> dict:
    """LangGraph interrupt로 실행을 잠시 멈추고 사람 승인 후 재개합니다."""
    from langgraph.checkpoint.memory import MemorySaver
    from langgraph.graph import END, START, StateGraph
    from langgraph.types import Command, interrupt

    def prepare_action(state: ApprovalState) -> dict:
        return {"action": state.get("action", "외부 장학 신청 메일 발송")}

    def human_approval(state: ApprovalState) -> dict:
        decision = interrupt({"질문": f"다음 작업을 승인하시겠습니까? -> {state['action']}"})
        return {"approved": bool(decision)}

    def execute_action(state: ApprovalState) -> dict:
        if state.get("approved"):
            return {"result": f"승인 완료: '{state['action']}' 실행됨"}
        return {"result": f"승인 거절: '{state['action']}' 취소됨"}

    builder = StateGraph(ApprovalState)
    builder.add_node("prepare", prepare_action)
    builder.add_node("approve", human_approval)
    builder.add_node("execute", execute_action)
    builder.add_edge(START, "prepare")
    builder.add_edge("prepare", "approve")
    builder.add_edge("approve", "execute")
    builder.add_edge("execute", END)

    graph = builder.compile(checkpointer=MemorySaver())
    cfg = {"configurable": {"thread_id": "demo-hitl-1"}}

    paused = graph.invoke({"action": "장학금 신청서 최종 제출"}, config=cfg)
    print("[1단계 interrupt 중단]:", paused.get("__interrupt__"))

    resumed = graph.invoke(Command(resume=True), config=cfg)
    print("[2단계 Command(resume=True) 재개 완료]:", resumed.get("result"))
    return resumed


if __name__ == "__main__":
    run_hitl_demo()
