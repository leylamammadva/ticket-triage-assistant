"""Score the rules-only pipeline on the hand-written evaluation set.

    python -m triage.evaluate
"""

from __future__ import annotations

import json
from pathlib import Path

from .pipeline import load_index, triage

ROOT = Path(__file__).resolve().parent.parent


def evaluate(path: Path = ROOT / "eval" / "tickets.jsonl", kb: Path = ROOT / "kb") -> dict:
    index = load_index(kb)
    rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
    result = {"total": len(rows), "category": 0, "priority": 0, "kb_top1": 0, "kb_top3": 0,
              "kb_expected": 0, "misses": []}
    for row in rows:
        report = triage(row["text"], index)
        if report.category == row["category"]:
            result["category"] += 1
        else:
            result["misses"].append((row["id"], "category", row["category"], report.category))
        if report.priority == row["priority"]:
            result["priority"] += 1
        else:
            result["misses"].append((row["id"], "priority", row["priority"], report.priority))
        if row["kb"]:
            result["kb_expected"] += 1
            ids = [h.id for h in index.search(row["text"], top_n=3)]
            result["kb_top1"] += ids[:1] == [row["kb"]]
            result["kb_top3"] += row["kb"] in ids
            if row["kb"] not in ids:
                result["misses"].append((row["id"], "retrieval", row["kb"], ids))
    return result


def main() -> None:
    r = evaluate()
    n, k = r["total"], r["kb_expected"]
    print(f"Tickets: {n}")
    print(f"Category correct:      {r['category']}/{n}")
    print(f"Priority correct:      {r['priority']}/{n}")
    print(f"KB article in top 1:   {r['kb_top1']}/{k}")
    print(f"KB article in top 3:   {r['kb_top3']}/{k}")
    for miss in r["misses"]:
        print("MISS", miss)


if __name__ == "__main__":
    main()
