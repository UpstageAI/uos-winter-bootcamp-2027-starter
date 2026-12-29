# 일차별 복구 스냅샷 (`checkpoints/`)

전날 `app/` 핵심 구현을 놓쳤을 때 `python3 scripts/recover.py day1` (또는 `day2`, `day3`, `day4`, `solution`) 명령으로
본인의 도메인 파일(`data/`, `app/prompts.py`, `app/tools.py`, `app/ui_config.py`)은 유지한 채 코어 코드만 복구합니다.
