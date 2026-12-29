# uos-agent-template (2027 서울시립대 겨울학교 AI 에이전트 부트캠프)

> **기본 레퍼런스 도메인:** 서울시립대학교 교내·국가 장학금 공고 문서 기반 질의응답 에이전트  
> **실습 원칙:** 실무형 `app/` + `data/` 단일 구조 위에서 매일 `# TODO(Day N)` 핵심 기능을 구현하고, 본인 주제에 맞게 프롬프트·문서·도구·그래프 구조까지 확장합니다.

## 1. 빠른 시작 (Python 3.11-3.13 · `uv` 기준)

```bash
# 1) 환경 파일 복사 후 API 키 입력 (Git에는 절대 커밋하지 않습니다)
cp .env.example .env

# 2) 가상환경 및 의존성 설치 (LangGraph 1.3+ / Gradio 5 기준)
uv sync

# 3) 계약·레퍼런스 스모크 테스트 실행 (API 키 없이 오프라인 검증 가능)
uv run python -m unittest discover -s tests -v

# 4) 5문항 자동 평가 실행 (UPSTAGE_API_KEY 설정 후 실제 LangGraph 검증)
uv run python -m app.evaluate

# [본인 주제 적용(Adapt) 이후에는 계약 + 내 도구 단위 테스트를 실행해 검증]
uv run python -m unittest tests/test_contracts.py tests/test_my_tool.py -v

# 5) 로컬 통합 웹 서버 실행 (FastAPI /chat + Gradio 5 /ui)
uv run uvicorn app.server:app --host 0.0.0.0 --port 7860
```

브라우저에서 `http://localhost:7860` (또는 `http://localhost:7860/ui`)로 접속해 확인합니다.

## 2. 폴더 구성 (`app/` · `data/` · `labs/` · `checkpoints/`)

| 폴더 / 파일 | 역할 | 일차별 구현 · 개인 주제 확장 포인트 |
|---|---|---|
| `app/llm.py` · `app/schemas.py` · `app/prompts.py` | LLM 호출 · 입출력 계약 · 프롬프트/키워드 | **Day 1:** Solar Mini 4.5(`solar-mini-4-5`, 기본) / Solar Pro 4(Day 4 모델 라우팅 비교) 계약 + 내 주제 프롬프트 |
| `app/rag.py` · `scripts/parse_pdf.py` · `data/docs/` | 문서 파싱 · Chroma 검색 · 도메인 문서 | **Day 2:** 표 포함 PDF 파싱(`Document Parse`) + 내 문서 2-3건 (`rag.py` 확장 가능) |
| `app/tools.py` · `app/graph.py` | `@tool` 3종 템플릿 · LangGraph StateGraph | **Day 3:** ToolNode 루프·안전장치(`# TODO`) + 나만의 도구 1개 (`tool` 직행 분기 + `tests/test_my_tool.py` 3케이스 TDD) |
| `app/guardrails.py` · `app/evaluate.py` · `data/eval_cases.json` | 보안 가드레일 · 5문항 자동 평가 | **Day 4:** PII/인젝션 차단(`# TODO`) + 내 5문항 Before/After 개선(`--judge` 지원) |
| `app/server.py` · `app/ui_config.py` · `Dockerfile` | FastAPI(SSE) + Gradio 5 · 배포 이미지 | **Day 5:** UID 1000 Docker + 시간당 호출 상한 + 웹 마운트 -> HuggingFace Spaces 배포 |
| `labs/` | **대표 오류 4종(`error1-4`, `--live`) + 오전 데모 3종** | `demo_hitl.py` · `demo_multi_agent.py` · `demo_fastmcp.py` 포함 |
| `docs/design-sheet-template.md` · `docs/stretch-cards.md` | **1페이지 설계서 양식 · 심화 카드** | Day 1 서비스 설계서 초안 양식 + 조기 완료 시 추가 도전 과제 5종 |
| `checkpoints/` · `scripts/recover.py` · `scripts/make_starter.py` | 복구 스냅샷 (`day1-4`) · Starter 생성기 | 진도 지연 시 `python3 scripts/recover.py dayN`으로 `app/` 코어만 복구 |
| `AGENTS.md` | **AI 코딩 협업 규칙 (`Spec/Verify-First`)** | AI 코딩 도구 사용 시 지켜야 할 스택·계약·검증 규칙 |

## 3. 처음 시작(`Use this template`) · 일일 LMS 과제 제출 & 1분 복구

### 처음 시작 (Day 1 오전 1회만 실행)
1. 스타터 템플릿 저장소(<https://github.com/UpstageAI/uos-winter-bootcamp-2027-starter>)에서 **`Use this template` -> `Create a new repository`**로 본인 계정 `Public` 저장소를 만듭니다. (`Fork`가 아닙니다. 만약 `.zip`으로 배포받았다면 압축 해제 후 `git init`으로 본인 빈 저장소에 연결하세요.)
2. 한글·공백 없는 경로에 `git clone https://github.com/<내-아이디>/<내-저장소>.git` 후 `cd <내-저장소>` -> `cp .env.example .env` -> `uv sync`를 실행합니다.

### 매일 종료 전 GitHub 푸시 & LMS 제출
```bash
# .env가 추적되지 않는지 반드시 먼저 확인 후 푸시 -> GitHub 커밋/저장소 URL을 LMS 과제란에 제출
git status
git add app/ data/ tests/ README.md
git commit -m "Day 1: 기본 골격 구현 및 내 주제 prompts.py 적용"
git push origin main
```

전날 진도를 놓쳤을 때는 본인 도메인 데이터(`data/`, `prompts.py`, `tools.py`, `ui_config.py`)를 건드리지 않고 아래처럼 코어 파일만 1분 내 복구합니다.

```bash
uv run python scripts/recover.py day1
```

## 4. HuggingFace Spaces (Docker) 배포 시 참고

HuggingFace Spaces에 Docker Space로 올릴 때는 Space 저장소 `README.md` 맨 위에 아래 YAML 프론트매터를 추가하고, Space Settings -> Secrets에 `UPSTAGE_API_KEY`·`LANGSMITH_API_KEY`·`RATE_LIMIT_PER_HOUR`(기본 `20`)을 등록합니다. **절대 `.env` 파일을 웹 UI에 직접 업로드하지 마세요.**

```yaml
---
title: My UOS AI Agent
sdk: docker
app_port: 7860
---
```

---

## 5. [Day 5 포트폴리오 제출용] 내 서비스 요약 (학생 작성란)

- **서비스 이름:** (예: 서울시립대 장학금 자격 안내 Agent)
- **HuggingFace Spaces URL:** `https://huggingface.co/spaces/<아이디>/<저장소명>`
- **최종 웹 갤러리 아카이브 제출(선택):** <https://github.com/UpstageAI/uos-winter-bootcamp-2027-projects> (`projects/uosNN-project-name/` PR)
- **내가 바꾼 핵심 요소 (`app/` · `data/`):**
  1. `app/prompts.py` · `data/docs/`: 내 서비스 도메인과 참고 문서 2-3건
  2. `app/tools.py`: 나만의 `@tool` 1개 (필요 시 `app/rag.py` · `app/graph.py` 확장)
  3. `app/ui_config.py`: 웹 화면 제목 · 예시 질문 3개
- **Harness 5문항 Before / After 개선 결과:**
  - **Before:** 3 / 5 통과 (실패 사유: ...)
  - **개선 내용:** ...
  - **After:** 5 / 5 통과
