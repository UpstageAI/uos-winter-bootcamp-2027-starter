"""[Day 5] FastAPI(SSE) + Gradio 5 단일 포트(7860) 통합 웹 서버."""

from __future__ import annotations

import os
import time

import gradio as gr
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import RedirectResponse, StreamingResponse
from pydantic import BaseModel

from app.graph import build_langgraph
from app.ui_config import APP_DESC, APP_TITLE, EXAMPLE_QUESTIONS

_RECENT_CALLS: dict[str, list[float]] = {}


class ChatRequest(BaseModel):
    """POST /chat JSON 요청 본문 스키마."""

    message: str
    session_id: str = "default"


def _is_rate_limited(client_key: str) -> bool:
    """공개 웹 서비스 과다 호출 방지를 위한 시간당 횟수 제한."""
    cap = int(os.getenv("RATE_LIMIT_PER_HOUR", "20"))
    if cap <= 0:
        return False
    now = time.time()
    recent = [t for t in _RECENT_CALLS.get(client_key, []) if now - t < 3600]
    if len(recent) >= cap:
        _RECENT_CALLS[client_key] = recent
        return True
    recent.append(now)
    _RECENT_CALLS[client_key] = recent
    return False


def create_app() -> FastAPI:
    """FastAPI와 Gradio 5를 단일 포트(/ui + / 리다이렉트)로 마운트합니다.

    # TODO(Day 5):
    # - [Spec] GET /, GET /health, POST /chat(SSE), Gradio /ui 제공 및 시간당 호출 제한·예외 복구 적용
    # - [Spec EN] Mount FastAPI SSE (/chat) and Gradio 5 (/ui) on port 7860 with rate limiting and error handling
    # - [Repro] uv run uvicorn app.server:app --port 7860 기동 후 /health·/chat·/ui 확인
    # - [Verify] uv run python -m unittest tests/test_contracts.py -v 및 배포 후 공개 URL 응답·키 미노출 확인
    # - [Agentic Tip] Gradio 대신 Streamlit으로 바꾸려면 app/server.py와 Dockerfile CMD만 조정하세요.
    """
    raise NotImplementedError("TODO(Day 5): FastAPI SSE + Gradio 마운트 코드를 점검·완성하세요.")


app = create_app()
