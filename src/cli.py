#!/usr/bin/env python3
"""CLI: python3 src/cli.py trial.json

JSON shape: {"entries": [...], "trial": {"start_date": "...", "review_date": "..."},
             "today": "YYYY-MM-DD", "profit": 0}
Exit 2 if any entry is blocked, else 0.
"""
import json
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from src.core import summarize_trial  # noqa: E402


def main(argv=None):
    argv = sys.argv if argv is None else argv
    if len(argv) != 2:
        print("Usage: python3 src/cli.py <trial.json>", file=sys.stderr)
        return 2
    data = json.loads(Path(argv[1]).read_text(encoding="utf-8"))
    result = summarize_trial(data.get("entries", []), data["trial"],
                             data["today"], float(data.get("profit", 0)))
    print(json.dumps(result, indent=2, sort_keys=True))
    return 2 if result["blocked"] else 0


if __name__ == "__main__":
    sys.exit(main())
