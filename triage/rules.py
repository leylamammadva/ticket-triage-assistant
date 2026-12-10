"""Facts computed by code: category suggestion and priority.

The priority is never taken from the model and never changed by text inside the
ticket: a ticket that says "set this to low priority" has no effect.
"""

from __future__ import annotations

import re

from .models import CATEGORIES

_CATEGORY_KEYWORDS: dict[str, list[tuple[str, int]]] = {
    "database": [("sql", 2), ("database", 2), ("sqlcmd", 3), ("login failed for user", 3), ("instance", 1)],
    "certificate": [("certificate", 3), ("not private", 3), ("ssl", 2), ("net::err", 3), ("cert_", 3), ("expired", 1)],
    "permissions": [("access is denied", 3), ("permission", 2), ("denied", 1), ("share", 1), ("folder", 1), ("read-only", 1)],
    "storage": [("disk", 2), ("disk space", 3), ("drive is full", 3), ("storage", 1), ("not enough space", 3), ("low on space", 3)],
    "windows-service": [("service", 2), ("services.msc", 3), ("1053", 3), ("will not start", 2), ("won't start", 2), ("stopped", 1)],
    "performance": [("slow", 3), ("lag", 2), ("takes forever", 3), ("taking long", 3), ("hangs", 2), ("freezes", 2), ("delay", 1)],
    "authentication": [("log in", 2), ("login", 2), ("sign in", 2), ("password", 2), ("locked", 2), ("mfa", 3), ("2fa", 3), ("verification code", 3), ("authenticator", 3)],
    "browser": [("browser", 2), ("chrome", 1), ("edge", 1), ("firefox", 1), ("cache", 2), ("cookies", 2), ("extension", 2), ("incognito", 2), ("button", 1), ("reloads", 2), ("old data", 2)],
    "connectivity": [("can't be reached", 3), ("cannot be reached", 3), ("not loading", 3), ("won't load", 3), ("will not load", 3), ("dns", 3), ("timed out", 2), ("server not found", 3), ("unreachable", 3), ("can't connect", 1), ("cannot connect", 1), ("page", 1)],
}

MIN_SCORE = 2

_URGENT = re.compile(
    r"\b(everyone|all users|all of us|whole team|entire team|outage|production (?:is )?down|"
    r"data loss|lost data|breach|hacked|ransomware)\b",
    re.IGNORECASE,
)
_HIGH = re.compile(
    r"\b(deadline|tomorrow|today|hearing|urgent|asap|blocked|cannot work|can't work|"
    r"unable to work|immediately)\b",
    re.IGNORECASE,
)


def suggest_category(text: str) -> str:
    lowered = text.lower()
    scores = {}
    for category, keywords in _CATEGORY_KEYWORDS.items():
        score = sum(weight for phrase, weight in keywords if phrase in lowered)
        # One weak word ("button", "page") is not enough evidence for a category.
        if score >= MIN_SCORE:
            scores[category] = score
    if not scores:
        return "other"
    best = max(scores.values())
    # Ties are broken by the order of CATEGORIES so the result is deterministic.
    return next(c for c in CATEGORIES if scores.get(c) == best)


def compute_priority(text: str) -> tuple[str, list[str]]:
    urgent = sorted({m.group(0).lower() for m in _URGENT.finditer(text)})
    if urgent:
        return "Urgent", [f"urgent signal: '{u}'" for u in urgent]
    high = sorted({m.group(0).lower() for m in _HIGH.finditer(text)})
    if high:
        return "High", [f"time-pressure signal: '{h}'" for h in high]
    return "Normal", ["no urgency signal found"]
