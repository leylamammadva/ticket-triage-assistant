from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .pipeline import load_index, triage


def render(report) -> str:
    lines = [
        f"Category: {report.category} (from {report.category_source})",
        f"Priority: {report.priority}  [{'; '.join(report.priority_reasons)}]",
        "Suggested articles:",
        *[f"  - {h.id} {h.title} (score {h.score})" for h in report.articles],
    ]
    if report.summary:
        lines += ["", f"Summary: {report.summary}"]
    if report.evidence:
        lines += ["Evidence quoted from the ticket:", *[f'  - "{e}"' for e in report.evidence]]
    if report.questions:
        lines += ["Questions to ask:", *[f"  - {q}" for q in report.questions]]
    if report.draft_reply:
        lines += ["", "Draft reply (review before sending):", report.draft_reply]
    if report.warnings:
        lines += ["", "WARNINGS:", *[f"  ! {w}" for w in report.warnings]]
    lines += ["", f"Mode: {report.mode}. This is an assistant: the analyst decides."]
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="triage", description="Triage a support ticket.")
    parser.add_argument("ticket", type=Path, help="text file with the ticket")
    parser.add_argument("--kb", type=Path, default=Path(__file__).resolve().parent.parent / "kb")
    parser.add_argument("--llm", choices=["none", "gemini"], default="none")
    args = parser.parse_args(argv)

    index = load_index(args.kb)
    llm = None
    if args.llm == "gemini":
        from .llm import GeminiLLM

        llm = GeminiLLM()
    print(render(triage(args.ticket.read_text(encoding="utf-8"), index, llm)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
