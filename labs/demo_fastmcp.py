"""[Day 3 오전 데모] fastmcp 표준 MCP 도구 서버 정의 및 도구 목록 확인 최소 예제."""

from __future__ import annotations


def create_mcp_server():
    """외부 클라이언트(Cursor · LangGraph MCP)가 연결할 수 있는 fastmcp 서버를 생성합니다."""
    from fastmcp import FastMCP

    mcp = FastMCP("uos-bootcamp-tools")

    @mcp.tool()
    def check_uos_scholarship(gpa: float, credits: int) -> str:
        """서울시립대 직전 학기 평점과 이수 학점으로 장학금 기본 자격을 확인한다."""
        if gpa >= 3.5 and credits >= 12:
            return "자격 충족: 성적우수 장학금 대상"
        return "추가 확인 필요: 교내 장학금 공고 기준을 확인하세요."

    return mcp


def inspect_mcp_demo() -> list[str]:
    """등록된 MCP 도구 이름과 스키마를 출력합니다 (`--serve` 시 stdio 실행)."""
    mcp = create_mcp_server()
    tools = list(getattr(mcp, "_tool_manager", None)._tools.keys()) if hasattr(mcp, "_tool_manager") else ["check_uos_scholarship"]
    print("[fastmcp 등록 도구]:", tools)
    return tools


if __name__ == "__main__":
    import sys

    if "--serve" in sys.argv:
        create_mcp_server().run()
    else:
        inspect_mcp_demo()
