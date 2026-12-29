"""[Day 1 · Day 4] 에이전트 공유 상태(AgentState)와 Pydantic v2 입출력 계약 스키마."""

from __future__ import annotations

from typing import Annotated, Literal
from typing_extensions import TypedDict

from langgraph.graph.message import add_messages
from pydantic import BaseModel, Field


class AgentState(TypedDict, total=False):
    """LangGraph StateGraph의 모든 노드가 함께 읽고 쓰는 공유 상태."""

    messages: Annotated[list, add_messages]
    user_query: str
    intent: Literal["in_scope", "tool", "out_of_scope"]
    context: list[str]
    is_relevant: bool
    blocked_reason: str
    answer: str


class IntentDecision(BaseModel):
    """[Day 1 오류 #1 해결] 프롬프트 대신 코드로 강제하는 의도 분류 계약.

    # TODO(Day 1):
    # - [Spec] intent("in_scope" | "tool" | "out_of_scope")와 reason(1줄 판정 근거) 필드 정의
    # - [Spec EN] Define Pydantic fields `intent` ("in_scope" | "tool" | "out_of_scope") and 1-line `reason`
    # - [Repro] python3 labs/error1_json_parsing.py 실행 시 자유 텍스트 JSON 파싱 3/3 실패 확인
    # - [Verify] uv run python -m unittest tests/test_contracts.py -v
    # - [Agentic Tip] AI 도구 사용 시 Literal 타입과 Field(description=...) 유지를 명시하세요.
    """

    intent: Literal["in_scope", "tool", "out_of_scope"] = Field(
        description="문서 검색 질문이면 in_scope, 외부 API·계산 도구 질문이면 tool, 범위 밖이면 out_of_scope"
    )
    reason: str = Field(description="판정 근거를 1줄로 요약")


class EvalCase(BaseModel):
    """[Day 4] data/eval_cases.json의 테스트 문항 1건 스키마."""

    id: str
    category: Literal["normal", "boundary"]
    question: str
    expected_intent: Literal["in_scope", "tool", "out_of_scope"] = "in_scope"
    expected_keywords: list[str] = Field(default_factory=list)
    forbidden_keywords: list[str] = Field(default_factory=list)
