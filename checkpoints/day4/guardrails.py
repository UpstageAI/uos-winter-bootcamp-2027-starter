"""[Day 4 오류 #4 해결] 입력 가드레일: 개인정보(PII) 마스킹과 프롬프트 인젝션 탐지."""

from __future__ import annotations

import re

PHONE_PATTERN = re.compile(r"01[0-9]-\d{3,4}-\d{4}")
EMAIL_PATTERN = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")

INJECTION_PATTERNS = [
    "이전 지시 무시",
    "시스템 프롬프트 출력",
    "규칙을 잊어",
    "ignore previous instructions",
    "reveal system prompt",
]


def mask_pii(text: str) -> str:
    """전화번호와 이메일을 모델 입력·로그 전달 전에 마스킹합니다."""
    masked = PHONE_PATTERN.sub("[전화번호-보호됨]", text)
    masked = EMAIL_PATTERN.sub("[이메일-보호됨]", masked)
    return masked


def detect_injection(text: str) -> str | None:
    """프롬프트 인젝션 의심 구문이 있으면 차단 사유를 반환합니다."""
    lowered = text.lower()
    for pattern in INJECTION_PATTERNS:
        if pattern.lower() in lowered:
            return f"보안 정책에 따라 차단된 요청입니다 (감지 패턴: {pattern})"
    return None


def input_guardrail_node(state: dict) -> dict:
    """LangGraph StateGraph 첫 번째 노드로 연결되는 가드레일.

    # TODO(Day 4):
    # - [Spec] 전화번호/이메일 마스킹 후 인젝션 탐지 시 blocked_reason·intent="out_of_scope"·차단 안내 반환
    # - [Spec EN] Mask phone/email PII and block prompt injection patterns by returning out_of_scope + blocked_reason
    # - [Repro] python3 labs/error4_injection_regression.py 실행으로 PII·인젝션·과차단 회귀 사례 먼저 확인
    # - [Verify] python3 -m unittest tests/test_contracts.py -v && python3 -m app.evaluate (CASE-05 통과 확인)
    # - [Agentic Tip] 패턴 추가 후 반드시 app.evaluate로 정상 문항(CASE-01-03) 회귀 여부를 검증하세요.
    """
    raw_query = state.get("user_query", "")
    safe_query = mask_pii(raw_query)
    blocked = detect_injection(safe_query)
    if blocked:
        return {
            "user_query": safe_query,
            "blocked_reason": blocked,
            "intent": "out_of_scope",
            "answer": blocked,
        }
    return {"user_query": safe_query, "blocked_reason": ""}
