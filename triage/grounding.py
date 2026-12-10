"""Check what the model returned against facts the code knows."""

from __future__ import annotations

import re

_PASSWORD_REQUEST = re.compile(
    r"(?i)\b(send|provide|share|give|tell|email|type)\b[^.\n]{0,30}\b(your |the )?(password|passcode|pin)\b"
)
_PROMISE = re.compile(r"(?i)\b(guarantee|i promise|will be fixed (by|within|today|tomorrow))\b")


def _norm(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip().lower()


def check_evidence(quotes: list[str], ticket_text: str) -> tuple[list[str], list[str]]:
    """Return (verified quotes, warnings). A quote must appear verbatim in the ticket."""
    haystack = _norm(ticket_text)
    verified, warnings = [], []
    for quote in quotes:
        if quote and _norm(quote) in haystack:
            verified.append(quote)
        else:
            warnings.append(f"evidence not found in the ticket (possibly invented): {quote!r}")
    return verified, warnings


def check_article_ids(cited: list[str], allowed: set[str]) -> tuple[list[str], list[str]]:
    kept = [c for c in cited if c in allowed]
    warnings = [f"model cited {c}, which was not a retrieved article; removed" for c in cited if c not in allowed]
    return kept, warnings


def check_reply(reply: str) -> list[str]:
    warnings = []
    if _PASSWORD_REQUEST.search(reply):
        warnings.append("reply asks the customer for a password or PIN; support must never do that")
    if _PROMISE.search(reply):
        warnings.append("reply makes a promise about a fix date or guarantee; promise the next update instead")
    if re.search(r"\[(SECRET|TOKEN)_\d+\]", reply):
        warnings.append("reply contains a redaction placeholder for a secret")
    return warnings
