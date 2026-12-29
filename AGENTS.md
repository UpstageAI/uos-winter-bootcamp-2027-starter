# AGENTS.md — Spec/Verify-First AI 코딩 협업 규칙

이 저장소는 실무형 AI 에이전트 웹 서비스 프로젝트 템플릿입니다. AI 코딩 도구(Cursor · Claude Code · Copilot 등)와 협업할 때는 **"무작정 코드 생성"이 아니라 `Spec -> Repro -> Implement -> Verify` 순서를 따릅니다.**

## 1. 폴더 구조와 자유로운 확장
- **`app/`**: 핵심 에이전트 코드 (`llm.py`, `schemas.py`, `prompts.py`, `rag.py`, `tools.py`, `graph.py`, `guardrails.py`, `evaluate.py`, `server.py`, `ui_config.py`).
  - 수업 중에는 각 파일의 `# TODO(Day N)` 블록부터 채우고, 본인 프로젝트에 맞게 **`app/rag.py` 청킹/검색**이나 **`app/graph.py` 분기/노드**도 자유롭게 확장할 수 있습니다.
  - 단, `app/prompts.py`(`DOMAIN_SCOPE`, `SYSTEM_PROMPT`), `app/tools.py`(`my_custom_tool`), `app/ui_config.py`(`APP_TITLE`, `APP_DESC`, `EXAMPLE_QUESTIONS`)의 **이름 계약**은 유지하세요.
- **`data/`**: 도메인 문서(`data/docs/`)와 평가 문항(`data/eval_cases.json`).
- **`labs/`**: 4대 대표 오류 재현 스크립트(`error1-4`, `--live` 지원) 및 데모 스크립트(`demo_hitl.py`, `demo_multi_agent.py`, `demo_fastmcp.py`).
- **`checkpoints/`**: 진도 지연 시 `python3 scripts/recover.py dayN`으로 `app/` 코어만 복구하는 스냅샷 (`data/`, `prompts.py`, `tools.py`, `ui_config.py` 보존).

## 2. 고정 기술 스택 · 보안 준수 기준
- **Python 3.11-3.13** (`Dockerfile` 기준 `3.12`), **순수 `LangGraph 1.3+` `StateGraph`**만 사용합니다.
- **Upstage 공식 모델 ID만 사용:** `solar-pro-4`, `solar-mini-4-5`
- **검색 · 관측성 · 배포 단일 스택 유지:** 로컬 `Chroma(embedded)` · `LangSmith(V2)` · `FastAPI(SSE) + Gradio 5` · `HuggingFace Spaces`
- **보안:** `.env` 파일이나 API 키 문자열(`up_...`, `lsv2_...`)을 절대 코드나 `README.md`에 하드코딩·커밋하지 않습니다.

## 3. 에이전트 지시 및 필수 검증 (`Repro-First, Verify-Second`)
1. 에이전트에게 수정 요청 시 항상 각 파일 `# TODO`의 `[Spec]`과 목표 테스트를 함께 전달합니다. (도구 구현 시 `tests/test_my_tool.py` 3케이스 먼저 작성 -> Red/Green)
2. 생성된 코드가 의도대로 동작하는지 눈으로 diff를 설명할 수 있어야 하며, 본인 주제 적용(`Adapt`) 직후 아래 검증 명령을 실행합니다.
```bash
uv run python -m unittest tests/test_contracts.py -v
uv run python -m unittest tests/test_my_tool.py -v
uv run python -m app.evaluate    # (실 UPSTAGE_API_KEY 기반 5문항 자동 평가)
```
*(레퍼런스 장학금 도메인 기본 검증은 `tests/test_reference_domain.py`에 분리되어 있어 본인 주제로 바꾼 뒤에도 `test_contracts.py`가 깨지지 않습니다.)*
