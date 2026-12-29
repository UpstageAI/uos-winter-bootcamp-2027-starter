"""uos-agent-template 도메인 무관 계약 테스트 (`tests/test_contracts.py`).

수강생이 Day 1-5 동안 본인 도메인(`prompts.py`, `data/docs/`, `tools.py`, `eval_cases.json`)으로
교체한 뒤에도 항상 통과해야 하는 구조·보안·설정·복구 계약을 검증합니다.
"""

from __future__ import annotations

import ast
import json
import re
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
IGNORED_DIRS = {".venv", "__pycache__", ".git", ".pytest_cache", "chroma_data"}
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def _is_ignored(path: Path) -> bool:
    return any(part in IGNORED_DIRS for part in path.relative_to(ROOT).parts)

from tests._stubs import install_missing_stubs  # noqa: E402

install_missing_stubs()

from app.prompts import DOMAIN_SCOPE, SYSTEM_PROMPT  # noqa: E402
from app.tools import my_custom_tool  # noqa: E402
from app.ui_config import APP_DESC, APP_TITLE, EXAMPLE_QUESTIONS  # noqa: E402
from scripts.recover import restore_checkpoint  # noqa: E402


class DomainAgnosticContractTest(unittest.TestCase):
    def test_all_python_files_parse_cleanly(self):
        for py_file in ROOT.rglob("*.py"):
            if _is_ignored(py_file):
                continue
            ast.parse(py_file.read_text(encoding="utf-8"), filename=str(py_file))

    def test_no_secret_keys_leaked_in_repo(self):
        secret_patterns = [
            re.compile(r"up_[A-Za-z0-9]{10,}"),
            re.compile(r"lsv2_[A-Za-z0-9_]{10,}"),
        ]
        for file_path in ROOT.rglob("*"):
            if _is_ignored(file_path) or file_path.is_dir() or file_path.suffix not in {".py", ".md", ".json", ".toml", ".txt"}:
                continue
            if file_path.name == ".env.example":
                continue
            text = file_path.read_text(encoding="utf-8")
            for pat in secret_patterns:
                self.assertIsNone(pat.search(text), f"실제 API 키 문자열 노출 의심 ({pat.pattern}): {file_path}")

    def test_app_remains_clean_single_path_without_offline_bloat(self):
        for py_file in (ROOT / "app").glob("*.py"):
            src = py_file.read_text(encoding="utf-8")
            self.assertNotIn("except ImportError", src, f"불필요한 ImportError 폴백 금지: {py_file.name}")
            self.assertNotIn("offline_rule_agent", src, f"이중 오프라인 경로 금지: {py_file.name}")

    def test_unified_model_names(self):
        llm_src = (ROOT / "app" / "llm.py").read_text(encoding="utf-8")
        self.assertIn('"solar-mini-4-5"', llm_src)
        self.assertIn('"solar-pro-4"', llm_src)

    def test_domain_contracts_present(self):
        self.assertTrue(DOMAIN_SCOPE.strip())
        self.assertTrue(SYSTEM_PROMPT.strip())
        self.assertTrue(APP_TITLE.strip())
        self.assertTrue(APP_DESC.strip())
        self.assertGreaterEqual(len(EXAMPLE_QUESTIONS), 1)
        self.assertTrue(callable(my_custom_tool) or hasattr(my_custom_tool, "invoke"))
        docs = [p for p in (ROOT / "data" / "docs").glob("*") if p.suffix.lower() in {".md", ".txt", ".pdf"}]
        self.assertGreaterEqual(len(docs), 1)

    def test_eval_cases_json_schema_valid(self):
        cases = json.loads((ROOT / "data" / "eval_cases.json").read_text(encoding="utf-8"))
        self.assertGreaterEqual(len(cases), 3)
        for item in cases:
            self.assertIn("id", item)
            self.assertIn("question", item)
            self.assertIn(item.get("expected_intent", "in_scope"), {"in_scope", "tool", "out_of_scope"})

    def test_deployment_and_graph_wiring(self):
        dockerfile = (ROOT / "Dockerfile").read_text(encoding="utf-8")
        self.assertIn("useradd -m -u 1000 user", dockerfile)
        self.assertIn("USER user", dockerfile)
        self.assertIn("7860", dockerfile)
        self.assertIn("app.server:app", dockerfile)

        pyproject = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
        self.assertIn("gradio>=5.0.0,<6.0.0", pyproject)
        self.assertIn('include = ["app*"]', pyproject)

        rag_src = (ROOT / "app" / "rag.py").read_text(encoding="utf-8")
        self.assertIn("def index_docs(", rag_src)
        self.assertIn("def search_docs(", rag_src)

        server_src = (ROOT / "app" / "server.py").read_text(encoding="utf-8")
        self.assertIn("def create_app(", server_src)
        self.assertIn('RedirectResponse(url="/ui")', server_src)
        self.assertIn("Cache-Control", server_src)
        self.assertIn("_is_rate_limited", server_src)
        self.assertNotIn("NotImplementedError", server_src)

        graph_src = (ROOT / "app" / "graph.py").read_text(encoding="utf-8")
        self.assertIn("ToolNode", graph_src)
        self.assertIn("tools_condition", graph_src)
        self.assertIn("IntentDecision", graph_src)
        self.assertIn("[Spec]", graph_src)
        self.assertIn("[Spec EN]", graph_src)
        self.assertTrue((ROOT / "AGENTS.md").exists())
        self.assertTrue((ROOT / "docs" / "design-sheet-template.md").exists())

    def test_checkpoints_recover_and_starter_export(self):
        for stage in ("day1", "day2", "day3", "day4"):
            stage_dir = ROOT / "checkpoints" / stage
            self.assertTrue(stage_dir.is_dir(), f"누락된 체크포인트 폴더: {stage_dir}")
            self.assertGreaterEqual(len(list(stage_dir.glob("*.py"))), 2)

        with tempfile.TemporaryDirectory() as tmp:
            tmp_root = Path(tmp) / "uos-agent-template"
            shutil.copytree(ROOT / "app", tmp_root / "app")
            shutil.copytree(ROOT / "checkpoints", tmp_root / "checkpoints")
            shutil.copytree(ROOT / "data", tmp_root / "data")
            marker = tmp_root / "app" / "prompts.py"
            marker.write_text("DOMAIN_SCOPE = '사용자 도메인'\n", encoding="utf-8")

            restored = restore_checkpoint("day2", target_root=tmp_root)
            self.assertIn("graph.py", restored)
            self.assertEqual(marker.read_text(encoding="utf-8"), "DOMAIN_SCOPE = '사용자 도메인'\n")
            self.assertIn("search_docs", (tmp_root / "app" / "rag.py").read_text(encoding="utf-8"))

            if (ROOT / "checkpoints" / "solution").exists() and (ROOT / "scripts" / "make_starter.py").exists():
                from scripts.make_starter import build_starter

                self.assertGreaterEqual(len(list((ROOT / "checkpoints" / "solution").glob("*.py"))), 2)
                starter_dir = Path(tmp) / "starter"
                build_starter(starter_dir, source_root=ROOT)
                self.assertFalse((starter_dir / "checkpoints" / "solution").exists())
                self.assertFalse((starter_dir / "tests" / "test_reference_domain.py").exists())
                self.assertFalse((starter_dir / "scripts" / "make_starter.py").exists())
                llm_src = (starter_dir / "app" / "llm.py").read_text(encoding="utf-8")
                rag_starter = (starter_dir / "app" / "rag.py").read_text(encoding="utf-8")
                server_starter = (starter_dir / "app" / "server.py").read_text(encoding="utf-8")
                self.assertIn("NotImplementedError", llm_src)
                self.assertIn("NotImplementedError", rag_starter)
                self.assertNotIn("NotImplementedError", server_starter)
                self.assertIn('RedirectResponse(url="/ui")', server_starter)


if __name__ == "__main__":
    unittest.main()
