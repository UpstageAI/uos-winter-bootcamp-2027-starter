#!/usr/bin/env python3
"""[Day 2 도우미] Upstage Document Parse로 data/docs/*.pdf를 .parsed.md로 미리 변환합니다."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from dotenv import load_dotenv  # noqa: E402
from app.rag import DOCS_DIR, parse_pdf_with_upstage  # noqa: E402


def main() -> None:
    load_dotenv()
    targets = [Path(arg) for arg in sys.argv[1:]] if len(sys.argv) > 1 else sorted(DOCS_DIR.glob("*.pdf"))
    if not targets:
        print(f"변환할 PDF 파일이 없습니다 ({DOCS_DIR}).")
        return

    for pdf_path in targets:
        if not pdf_path.exists():
            print(f"[건너뜀] 파일을 찾을 수 없습니다: {pdf_path}")
            continue
        markdown = parse_pdf_with_upstage(pdf_path)
        out_path = pdf_path.with_name(f"{pdf_path.stem}.parsed.md")
        out_path.write_text(markdown, encoding="utf-8")
        print(f"[완료] {pdf_path.name} -> {out_path.name} ({len(markdown)}자)")


if __name__ == "__main__":
    main()
