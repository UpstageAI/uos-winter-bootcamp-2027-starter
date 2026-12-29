"""[Day 2 - Day 4 통합] 순수 LangGraph 1.3+ StateGraph 에이전트 코어 (`app/graph.py`).

Day 2 Router/RAG -> Day 3 ToolNode 루프 -> Day 4 Guardrail을 이 파일 하나에 연결합니다.
"""

from __future__ import annotations

from langchain_core.messages import HumanMessage, SystemMessage
from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.prebuilt import ToolNode, tools_condition

from app.guardrails import input_guardrail_node
from app.llm import get_llm
from app.prompts import DOMAIN_SCOPE, SYSTEM_PROMPT
from app.rag import search_docs
from app.schemas import AgentState, IntentDecision
from app.tools import my_custom_tool


def intent_router_node(state: dict) -> dict:
    """[Day 2] Solar Mini + IntentDecision 계약으로 질문 의도를 분류합니다.

    # TODO(Day 2):
    # - [Spec] 차단 사유가 있으면 "out_of_scope", 아니면 get_llm("mini").with_structured_output(IntentDecision) 호출
    # - [Spec EN] Return out_of_scope when blocked; otherwise classify into in_scope | tool | out_of_scope via IntentDecision
    # - [Repro] python3 labs/error2_rag_and_scope.py 실행으로 Router 없을 때 환각 응답 먼저 확인
    # - [Verify] uv run python -m app.evaluate (CASE-04 out_of_scope 통과 확인)
    # - [Agentic Tip] 도메인/도구 설명을 router 프롬프트에 명시해 오분류를 줄이세요.
    """
    if state.get("blocked_reason"):
        return {"intent": "out_of_scope"}

    router_llm = get_llm(tier="mini").with_structured_output(IntentDecision)
    tool_desc = getattr(my_custom_tool, "description", "")
    decision = router_llm.invoke(
        f"서비스 범위: {DOMAIN_SCOPE}\n"
        f"사용 가능한 도구: {tool_desc}\n"
        f"사용자 질문: {state.get('user_query', '')}"
    )
    return {"intent": decision.intent}


def retrieve_node(state: dict) -> dict:
    """[Day 2] Chroma에서 근거 청크를 검색하고 관련 여부를 판별합니다."""
    hits = search_docs(state.get("user_query", ""), top_k=2)
    return {"context": hits, "is_relevant": len(hits) > 0}


def fallback_node(state: dict) -> dict:
    """[Day 2] 범위 밖이거나 근거 문서가 없으면 환각 대신 정중히 안내합니다."""
    if state.get("blocked_reason"):
        return {"answer": state["blocked_reason"]}
    return {"answer": f"죄송하지만 '{DOMAIN_SCOPE}' 범위를 벗어났거나 근거 문서가 없어 답변할 수 없습니다."}


def _trim_history(history: list, max_items: int = 6) -> list:
    """대화 이력 슬라이싱 시 앞머리에 고아 ToolMessage가 남지 않도록 쌍을 보호합니다."""
    trimmed = list(history[-max_items:])
    while trimmed and getattr(trimmed[0], "type", "") == "tool":
        trimmed.pop(0)
    return trimmed


def agent_node(state: dict) -> dict:
    """[Day 3] 검색 근거와 app/tools.py 도구를 조합해 답변합니다.

    # TODO(Day 3):
    # - [Spec] get_llm("mini").bind_tools([my_custom_tool]) 호출 + messages 대화 이력 및 ToolMessage 재진입 처리 (Day 4 라우팅 시 pro 전환 가능)
    # - [Spec EN] Bind [my_custom_tool] to Solar Mini 4.5 (default, switchable to Solar Pro 4 on Day 4), trim history safely, and return assistant messages
    # - [Repro] python3 labs/error3_tool_loop.py 실행으로 장애 도구 무한 루프 위험 먼저 확인
    # - [Verify] uv run python -m unittest tests/test_contracts.py -v (ToolNode·tools_condition 연결 확인)
    # - [Agentic Tip] 그래프 호출부 config에는 항상 recursion_limit 상한을 함께 지정하세요.
    """
    llm = get_llm(tier="mini").bind_tools([my_custom_tool])
    context_text = "\n\n".join(state.get("context", [])) or "검색된 문서 없음"
    system_msg = SystemMessage(content=f"{SYSTEM_PROMPT}\n\n[참고 문서]\n{context_text}")

    history = list(state.get("messages", []))
    if history and getattr(history[-1], "type", "") == "tool":
        response = llm.invoke([system_msg, *_trim_history(history, max_items=6)])
        return {"messages": [response], "answer": getattr(response, "content", "")}

    user_msg = HumanMessage(content=state.get("user_query", ""))
    response = llm.invoke([system_msg, *_trim_history(history, max_items=4), user_msg])
    return {"messages": [user_msg, response], "answer": getattr(response, "content", "")}


def build_langgraph():
    """LangGraph 1.3+ StateGraph 인스턴스를 조립해 반환합니다."""
    builder = StateGraph(AgentState)
    builder.add_node("guardrail", input_guardrail_node)
    builder.add_node("router", intent_router_node)
    builder.add_node("retrieve", retrieve_node)
    builder.add_node("fallback", fallback_node)
    builder.add_node("agent", agent_node)
    builder.add_node("tools", ToolNode([my_custom_tool]))

    builder.add_edge(START, "guardrail")
    builder.add_edge("guardrail", "router")
    builder.add_conditional_edges(
        "router",
        lambda s: "agent" if s.get("intent") == "tool" else ("retrieve" if s.get("intent") == "in_scope" else "fallback"),
        {"retrieve": "retrieve", "agent": "agent", "fallback": "fallback"},
    )
    builder.add_conditional_edges("retrieve", lambda s: "agent" if s.get("is_relevant") else "fallback", {"agent": "agent", "fallback": "fallback"})
    builder.add_conditional_edges("agent", tools_condition, {"tools": "tools", END: END})
    builder.add_edge("tools", "agent")
    builder.add_edge("fallback", END)

    return builder.compile(checkpointer=MemorySaver())
