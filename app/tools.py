"""[Day 3] 에이전트 도구(@tool) 정의 (3종 템플릿 제공).

아래 3종 템플릿 중 본인 프로젝트에 맞는 1종을 골라 `my_custom_tool` 이름으로 구현하세요.

# TODO(Day 3):
# - [Spec] LLM이 docstring과 인자 타입을 보고 정확히 호출할 수 있는 @tool 1개 구현 (장애 시 TOOL_UNAVAILABLE 반환)
# - [Spec EN] Implement one @tool named `my_custom_tool` with typed args, docstring, and TOOL_UNAVAILABLE fallback
# - [Repro] python3 labs/error3_tool_loop.py 실행으로 장애 도구 무한 재시도 현상 먼저 확인
# - [Verify] uv run python -m unittest tests/test_my_tool.py tests/test_contracts.py -v
# - [Agentic Tip] AI에게 새 도구를 시킬 때 먼저 tests/test_my_tool.py 3케이스를 본인 주제로 고치고(Red -> Green), docstring·Pydantic 인자 설명·예외 복구 반환문을 명세로 주세요.
"""

from __future__ import annotations

import os

from langchain_core.tools import tool


# =====================================================================
# 템플릿 A [기본값] 계산 · 검증형 (외부 키 없이 100% 안정 동작, 기본 추천)
# =====================================================================
@tool
def my_custom_tool(gpa: float, credits: int) -> str:
    """직전 학기 평점(4.5 만점)과 이수 학점으로 장학금 기본 지원 가능 여부를 계산한다."""
    if gpa < 0.0 or gpa > 4.5 or credits < 0:
        return "입력 오류: 평점은 0.0 - 4.5 사이, 학점은 0 이상이어야 합니다."
    if gpa >= 3.5 and credits >= 12:
        return f"자격 충족: 평점 {gpa}, {credits}학점으로 성적우수 장학금 기준에 맞습니다."
    if gpa >= 2.5 and credits >= 12:
        return f"부분 충족: 평점 {gpa}, {credits}학점으로 시대사랑 장학금 기준에 맞습니다."
    return f"기준 미달: 입력값(평점 {gpa}, {credits}학점)은 교내 주요 장학금 최소 기준 미만입니다."


# =====================================================================
# 템플릿 B [선택] 무인증 공개 REST API 3종 레시피 (API 키 0개 · 장애 시 TOOL_UNAVAILABLE 반환)
# =====================================================================
# B-1. 캠퍼스 날씨 조회 (Open-Meteo, 서울시립대 좌표 37.5838 / 127.0588, 키 없음)
# @tool
# def my_custom_tool(city_label: str = "서울시립대") -> str:
#     """서울시립대 캠퍼스의 현재 기온과 풍속을 Open-Meteo 공개 API로 조회한다."""
#     import httpx
#     try:
#         resp = httpx.get(
#             "https://api.open-meteo.com/v1/forecast",
#             params={"latitude": 37.5838, "longitude": 127.0588, "current_weather": "true"},
#             timeout=5.0,
#         )
#         resp.raise_for_status()
#         cw = resp.json().get("current_weather", {})
#         return f"{city_label} 현재 기온 {cw.get('temperature')}C, 풍속 {cw.get('windspeed')}km/h"
#     except Exception as exc:
#         return f"TOOL_UNAVAILABLE: {exc}. 재시도를 멈추고 기상청 안내를 권유하세요."

# B-2. 실시간 환율 조회 (Frankfurter ECB API, 키 없음)
# @tool
# def my_custom_tool(base: str = "USD", target: str = "KRW") -> str:
#     """기준 통화(base) 대비 대상 통화(target)의 최신 환율을 조회한다."""
#     import httpx
#     try:
#         resp = httpx.get("https://api.frankfurter.app/latest", params={"from": base, "to": target}, timeout=5.0)
#         resp.raise_for_status()
#         rate = resp.json().get("rates", {}).get(target)
#         return f"1 {base} = {rate} {target}"
#     except Exception as exc:
#         return f"TOOL_UNAVAILABLE: {exc}. 재시도를 멈추고 잠시 후 다시 확인하세요."

# B-3. 최신 논문 검색 (arXiv Atom API, 키 없음 · 공용 IP 3초당 1회 제한 유의)
# @tool
# def my_custom_tool(query: str) -> str:
#     """arXiv에서 키워드에 맞는 최신 연구 논문 제목을 최대 3편 조회한다."""
#     import httpx, xml.etree.ElementTree as ET
#     try:
#         resp = httpx.get(
#             "https://export.arxiv.org/api/query",
#             params={"search_query": f"all:{query}", "max_results": 3},
#             headers={"User-Agent": "uos-agent-template/0.1 (education-bootcamp)"},
#             timeout=10.0,
#         )
#         resp.raise_for_status()
#         root = ET.fromstring(resp.text)
#         ns = {"a": "http://www.w3.org/2005/Atom"}
#         titles = [t.text.strip().replace("\n", " ") for t in root.findall("a:entry/a:title", ns) if t.text]
#         return "\n".join(f"- {t}" for t in titles) or "검색된 논문이 없습니다."
#     except Exception as exc:
#         return f"TOOL_UNAVAILABLE: {exc}. 재시도를 멈추고 키워드를 바꿔 안내하세요."


# =====================================================================
# 템플릿 C [선택] Upstage Studio 워크플로우 API 호출형 (기존 UPSTAGE_API_KEY 재사용)
# =====================================================================
# @tool
# def my_custom_tool(document_text: str) -> str:
#     """Day 1에 구성한 Upstage Studio 워크플로우 엔드포인트로 입력 텍스트를 분석·추출한다."""
#     import httpx
#
#     endpoint = os.getenv("UPSTAGE_STUDIO_ENDPOINT", "").strip()
#     api_key = os.getenv("UPSTAGE_API_KEY", "").strip()
#     if not endpoint or not api_key:
#         return "TOOL_UNAVAILABLE: .env에 UPSTAGE_STUDIO_ENDPOINT와 UPSTAGE_API_KEY를 설정하세요."
#     try:
#         resp = httpx.post(
#             endpoint,
#             headers={"Authorization": f"Bearer {api_key}"},
#             json={"input": document_text},
#             timeout=15.0,
#         )
#         resp.raise_for_status()
#         return str(resp.json())
#     except Exception as exc:
#         return f"TOOL_UNAVAILABLE: Studio API 호출 실패 ({exc}). 재시도를 중단하세요."
