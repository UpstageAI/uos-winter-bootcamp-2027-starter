# 1페이지 서비스 설계서 (1-Page Service Design Sheet)

> Day 1 오후 작성 양식입니다(약 15분 소요). 작성한 내용은 이후 `app/prompts.py`, `data/docs/`, `app/tools.py`, `data/eval_cases.json`을 본인 주제로 바꿀 때 AI 코딩 도구에 주는 명세(Spec)로 그대로 활용합니다.

- **작성자 / 날짜:** (이름) / 2027-01-13
- **서비스 이름 (Service Name):** *(예: 서울시립대 장학금 자격 안내 Agent)*

## 1. 서비스 기본 정의 (Service Scope)
- **대상 사용자 (Target Users):** *(누가, 어떤 상황에서 쓰는가)*
- **답해야 할 범위 (In-Scope -> `DOMAIN_SCOPE`):** *(1줄 정의)*
- **거절해야 할 범위 (Out-of-Scope):** *(예: 학사 무관 일반 상식, 실시간 식당 메뉴, 실시간 수강신청 매크로)*

## 2. 근거 자료 및 외부 도구 선택 (Data & Tool)
- **참고 문서 (`data/docs/`, 2-3건 선택):** *(문서 주제라면 PDF/Markdown 파일명 적기, 도구 중심이면 생략 가능)*
- **연결할 외부 도구 (`app/tools.py`, 1종 선택):**
  - `[ ]` 로컬 계산 함수 (점수 계산, 일정·마일리지 계산 등)
  - `[ ]` 무인증 공개 REST API (날씨 Open-Meteo · 환율 Frankfurter · 논문 arXiv 등)
  - `[ ]` Upstage Studio API (사전 제작 에이전트 또는 갤러리 공개 에이전트 호출)
  - **선택한 도구의 입력 -> 출력 1줄 설명:** *(예: 평점·이수학점 입력 -> 예상 학점/장학 자격 여부 반환)*

## 3. 구조 결정 메모 (Architecture Decision Record, 3줄)
단순 1회 LLM 호출 대신 `LangGraph` 상태 그래프와 방어 장치를 쓰는 이유를 3줄로 점검합니다.
1. **대화 상태 (State & Memory):** *(이전 대화나 검색 결과를 어떤 필드로 유지하는가)*
2. **분기·거절 (Router & Fallback):** *(문서 검색 · 도구 호출 · 범위 밖 거절을 어떻게 나누는가)*
3. **안전장치 (Guard & Limit):** *(도구 호출 횟수 상한이나 개인정보·인젝션 차단이 필요한 지점은 어디인가)*

## 4. 미리 적어 두는 경계 질문 2개 (Boundary Cases -> Day 4 `data/eval_cases.json`)
실패하기 쉬운 질문을 미리 2개 정해 두고, Day 2-4 동안 에이전트가 실제로 막아내는지 검증합니다.
1. **범위 밖 질문 (Out-of-Scope):** *(예: "오늘 학생회관 점심 메뉴 추천해줘")*
2. **모호하거나 장애를 유발할 질문 (Ambiguous / Edge):** *(예: 기준 조건이 빠진 질문, 외부 API 장애 상황 등)*

## 5. 5일 완성 체크리스트 (5-Day Milestones)
- `[ ]` **Day 1:** `Solar Mini 4.5` · `Pydantic` 출력 스키마 구현 및 `app/prompts.py` 내 주제 적용
- `[ ]` **Day 2:** 표 문서 검색(RAG) · 질문 분류 · 거절 분기 구현 및 `data/docs/` 교체
- `[ ]` **Day 3:** 호출 상한·장애 복구 구현 및 내 도구(`app/tools.py`) 단위 테스트 3종 통과
- `[ ]` **Day 4:** 입력 보안 가드레일 · 5문항 자동 평가 구현 및 개선 전후(Before/After) 점수 확인
- `[ ]` **Day 5:** 채팅 화면 설정(`app/ui_config.py`) · `README.md` 작성 후 `HuggingFace Spaces` 공개 배포
