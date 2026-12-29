# 심화 확장 카드 (`Stretch Cards`) — 빠른 완주자 · CS/AI 전공생용

수업 기본 진도(`Follow` + 본인 주제 `Adapt`)를 일찍 끝낸 수강생은 아래 일차별 심화 과제에 도전해 포트폴리오 완성도를 높일 수 있습니다. *(각 카드 완료 후 `uv run python -m unittest tests/test_contracts.py -v`로 계약 보존을 확인하세요.)*

---

## Day 1 — `reasoning_effort` 지연·품질 벤치마크
- **목표:** `app/llm.py`의 `get_llm("pro", reasoning_effort="low" | "medium" | "high")`를 같은 질문 3건에 호출해 응답 시간(초)과 추론 정확도 차이를 비교합니다.
- **검증:** `README.md`에 본인 도메인에 가장 적합한 `reasoning_effort` 선택 근거 2줄 기록.

## Day 2 — `HITL (interrupt)` 사람 승인 분기 추가
- **참고 코드:** [labs/demo_hitl.py](../labs/demo_hitl.py)
- **목표:** `app/graph.py`에서 외부 메일·신청·수정 등 위험 작업 직전에 `interrupt()` 노드를 넣어 사용자 확인(`Command(resume=True)`) 후에만 실행되도록 확장합니다.
- **검증:** 중단-재개 실행 로그를 터미널에서 확인.

## Day 3 — `fastmcp` 서버 연결 또는 다중 `@tool` Tool Budget
- **참고 코드:** [labs/demo_fastmcp.py](../labs/demo_fastmcp.py), [labs/demo_multi_agent.py](../labs/demo_multi_agent.py)
- **목표:** `app/tools.py`에 보조 도구 1개를 추가해 총 2개 도구를 `bind_tools`로 연결하거나, `fastmcp` 서버를 별도 프로세스로 띄워 호출합니다.
- **검증:** 잘못된 인자 입력 시에도 `recursion_limit` 초과 없이 1회 안내로 종료되는지 확인.

## Day 4 — `LLM-as-a-Judge` 자동 평가 + 10문항 확장
- **목표:** `data/eval_cases.json`을 10문항(정상 6 + 경계·공격 4)으로 늘리고, `uv run python -m app.evaluate --live --judge`를 실행해 규칙 통과율과 LLM Judge 점수를 비교합니다.
- **검증:** `README.md` Before/After 표에 10문항 기준 개선 수치를 추가.

## Day 5 — 노드별·토큰별 실시간 SSE 스트리밍 + 커스텀 Docker 최적화
- **목표:** `app/server.py`의 `/chat` 엔드포인트에서 `graph.astream(..., stream_mode="messages")` 또는 노드 진행 상태와 토큰 청크가 브라우저/`curl -N`에서 실시간 스트리밍되도록 개선합니다.
- **검증:** `curl -N -X POST http://localhost:7860/chat -H "Content-Type: application/json" -d '{"message":"성적우수 기준은?"}'` 출력 확인.
