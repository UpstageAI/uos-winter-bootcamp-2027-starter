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
    fastapi_app = FastAPI(title=APP_TITLE)
    graph = build_langgraph()

    @fastapi_app.get("/")
    def root():
        return RedirectResponse(url="/ui")

    @fastapi_app.get("/health")
    def health():
        return {"status": "ok"}

    @fastapi_app.post("/chat")
    async def chat_sse(req: ChatRequest, request: Request):
        client_ip = request.client.host if request.client else req.session_id
        if _is_rate_limited(f"api:{client_ip}"):
            raise HTTPException(status_code=429, detail="시간당 요청 한도를 초과했습니다. 잠시 후 다시 시도하세요.")

        async def event_stream():
            config = {"configurable": {"thread_id": req.session_id}, "recursion_limit": 8}
            last_answer = ""
            try:
                async for update in graph.astream({"user_query": req.message}, config=config, stream_mode="updates"):
                    for node_name, node_out in update.items():
                        if isinstance(node_out, dict) and node_out.get("answer"):
                            last_answer = str(node_out["answer"])
                        yield f"data: [{node_name}] 완료\n\n"
                for line in last_answer.splitlines():
                    yield f"data: {line}\n\n"
            except Exception as exc:
                yield f"data: [오류] {exc}\n\n"

        return StreamingResponse(
            event_stream(),
            media_type="text/event-stream",
            headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
        )

    def gradio_reply(message: str, history: list, request: gr.Request = None) -> str:
        session_id = request.session_hash if request else "gradio-session"
        if _is_rate_limited(f"ui:{session_id}"):
            return "안내: 시간당 체험 요청 한도에 도달했습니다. 잠시 후 다시 시도해 주세요."
        try:
            res = graph.invoke(
                {"user_query": message},
                config={"configurable": {"thread_id": session_id}, "recursion_limit": 8},
            )
            return res.get("answer", "응답을 생성하지 못했습니다.")
        except Exception as exc:
            return f"일시적인 처리 오류가 발생했습니다. 질문을 다시 입력해 주세요. ({exc.__class__.__name__})"

    demo = gr.ChatInterface(
        fn=gradio_reply,
        type="messages",
        title=APP_TITLE,
        description=APP_DESC,
        examples=EXAMPLE_QUESTIONS,
        concurrency_limit=2,
    )
    return gr.mount_gradio_app(fastapi_app, demo, path="/ui")


app = create_app()
