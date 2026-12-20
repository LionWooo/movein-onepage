"""Export movein.tasks.TASKS to web/tasks.json (the static copy the page loads).

Run after editing ``movein/tasks.py``:  python3 scripts/export_tasks.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from movein.tasks import TASKS  # noqa: E402


def main() -> None:
    out = ROOT / "web" / "tasks.json"
    payload = {"version": 1, "exported_at": "2026-12-21", "tasks": TASKS}
    out.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {out} ({len(TASKS)} tasks)")


if __name__ == "__main__":
    main()
