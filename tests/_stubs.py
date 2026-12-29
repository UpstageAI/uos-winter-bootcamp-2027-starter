"""테스트 전용 스텁 헬퍼 — 서드파티 패키지가 없는 순정 Python 환경에서도 오프라인 계약 테스트가 돌도록 돕습니다."""

from __future__ import annotations

import sys
import types
from dataclasses import dataclass


def install_missing_stubs() -> None:
    """이미 설치된 패키지는 건드리지 않고, 미설치 서드파티 모듈만 최소 스텁으로 등록합니다."""
    if "pydantic" not in sys.modules:
        try:
            import pydantic  # noqa: F401
        except ImportError:
            mod = types.ModuleType("pydantic")

            class BaseModel:
                def __init__(self, **kwargs):
                    for k, v in kwargs.items():
                        setattr(self, k, v)

                @classmethod
                def model_validate(cls, data: dict):
                    return cls(**data)

                def model_dump(self) -> dict:
                    return dict(self.__dict__)

            mod.BaseModel = BaseModel
            mod.Field = lambda default=None, **kwargs: default
            sys.modules["pydantic"] = mod

    if "langgraph" not in sys.modules:
        try:
            import langgraph  # noqa: F401
        except ImportError:
            lg = types.ModuleType("langgraph")
            lg_graph = types.ModuleType("langgraph.graph")
            lg_msg = types.ModuleType("langgraph.graph.message")
            lg_cp = types.ModuleType("langgraph.checkpoint")
            lg_mem = types.ModuleType("langgraph.checkpoint.memory")
            lg_pre = types.ModuleType("langgraph.prebuilt")
            lg_msg.add_messages = lambda l, r: list(l) + list(r)
            lg_graph.START = "START"
            lg_graph.END = "END"
            lg_graph.StateGraph = object
            lg_mem.MemorySaver = object
            lg_pre.ToolNode = object
            lg_pre.tools_condition = lambda *a, **k: "END"
            sys.modules.update(
                {
                    "langgraph": lg,
                    "langgraph.graph": lg_graph,
                    "langgraph.graph.message": lg_msg,
                    "langgraph.checkpoint": lg_cp,
                    "langgraph.checkpoint.memory": lg_mem,
                    "langgraph.prebuilt": lg_pre,
                }
            )

    if "langchain_core" not in sys.modules:
        try:
            import langchain_core  # noqa: F401
        except ImportError:
            lc = types.ModuleType("langchain_core")
            lc_tools = types.ModuleType("langchain_core.tools")
            lc_msgs = types.ModuleType("langchain_core.messages")

            def _tool(fn=None, *a, **k):
                return fn if callable(fn) else (lambda w: w)

            @dataclass
            class _Msg:
                content: str = ""
                type: str = "human"

            lc_tools.tool = _tool
            lc_msgs.HumanMessage = _Msg
            lc_msgs.SystemMessage = _Msg
            sys.modules.update({"langchain_core": lc, "langchain_core.tools": lc_tools, "langchain_core.messages": lc_msgs})
