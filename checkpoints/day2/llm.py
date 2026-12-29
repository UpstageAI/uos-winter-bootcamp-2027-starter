"""[Day 1 · Day 4] Upstage Solar LLM 단일 팩토리 (`app/llm.py`)."""

from __future__ import annotations

import os
from typing import Literal

from dotenv import load_dotenv
from langchain_upstage import ChatUpstage

load_dotenv()


def get_model_name(tier: Literal["pro", "mini"] = "mini") -> str:
    """역할에 맞는 공식 Upstage 모델 식별자를 반환합니다."""
    return "solar-mini-4-5" if tier == "mini" else "solar-pro-4"


def get_llm(tier: Literal["pro", "mini"] = "mini", reasoning_effort: str = "medium") -> ChatUpstage:
    """LangGraph 노드에서 공통으로 쓰는 ChatUpstage 인스턴스를 생성합니다.

    # TODO(Day 1):
    # - [Spec] .env의 UPSTAGE_API_KEY를 읽어 tier="mini"면 solar-mini-4-5(기본), "pro"면 solar-pro-4 반환
    # - [Spec EN] Read UPSTAGE_API_KEY and return ChatUpstage(solar-mini-4-5 default for mini, solar-pro-4 for pro)
    # - [Repro] python3 labs/error1_json_parsing.py 실행 후 구조화 출력 필요성 확인
    # - [Verify] uv run python -m unittest tests/test_contracts.py -v
    # - [Agentic Tip] AI 에이전트에게 위 [Spec]과 [Verify]를 함께 주고 diff를 1줄씩 확인하세요.
    """
    api_key = os.getenv("UPSTAGE_API_KEY")
    if not api_key:
        raise ValueError("UPSTAGE_API_KEY가 설정되지 않았습니다. .env 파일을 확인하세요.")

    model = get_model_name(tier)
    if tier == "mini":
        return ChatUpstage(model=model, api_key=api_key)
    return ChatUpstage(model=model, api_key=api_key, reasoning_effort=reasoning_effort)
