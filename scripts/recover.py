#!/usr/bin/env python3
"""전날 진도 미완료 시 학생의 도메인 파일(prompts·tools·ui_config·data/)을 보존한 채 코어만 복구합니다."""

from __future__ import annotations

import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
VALID_STAGES = ("day1", "day2", "day3", "day4", "solution")
PROTECTED_APP_FILES = {"prompts.py", "tools.py", "ui_config.py"}


def restore_checkpoint(stage: str, target_root: Path | None = None) -> list[str]:
    """선택한 마일스톤(day1-day4, solution) 코어 파일을 app/으로 복사합니다."""
    if stage not in VALID_STAGES:
        raise ValueError(f"지원하지 않는 단계입니다: {stage} (가능: {', '.join(VALID_STAGES)})")

    base = target_root or ROOT
    src_dir = base / "checkpoints" / stage
    dst_dir = base / "app"
    if not src_dir.exists():
        raise FileNotFoundError(f"체크포인트 폴더를 찾을 수 없습니다: {src_dir}")

    restored: list[str] = []
    for py_file in sorted(src_dir.glob("*.py")):
        if py_file.name in PROTECTED_APP_FILES:
            continue
        shutil.copy2(py_file, dst_dir / py_file.name)
        restored.append(py_file.name)
    return restored


if __name__ == "__main__":
    if len(sys.argv) != 2 or sys.argv[1] not in VALID_STAGES:
        print(f"사용법: python3 scripts/recover.py [{'|'.join(VALID_STAGES)}]")
        raise SystemExit(1)

    copied = restore_checkpoint(sys.argv[1])
    print(f"[{sys.argv[1]}] 복구 완료 (data/ 및 prompts·tools·ui_config 무손상): {', '.join(copied)}")
