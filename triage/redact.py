"""Pseudonymize sensitive values before any text leaves the machine.

E-mail addresses and IP addresses get a placeholder and can be restored in the
final reply (they belong to the customer). Secrets and tokens are replaced and
are never restored.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field

# Order matters: secrets first so "password: x@y.com" is removed as a whole.
_PATTERNS = [
    ("SECRET", re.compile(r"(?i)\b(?:password|passwd|pwd|secret|api[_-]?key|token)\b\s*[:=]\s*\S+")),
    ("TOKEN", re.compile(r"\bBearer\s+[A-Za-z0-9._\-]{20,}|\b[A-Fa-f0-9]{32,}\b")),
    ("EMAIL", re.compile(r"[\w.+\-]+@[\w\-]+(?:\.[\w\-]+)+")),
    ("IP", re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}\b")),
]
_RESTORABLE = {"EMAIL", "IP"}


@dataclass
class Redaction:
    text: str
    mapping: dict[str, str] = field(default_factory=dict)  # placeholder -> original
    counts: dict[str, int] = field(default_factory=dict)

    def restore(self, text: str) -> str:
        """Put e-mails and IPs back. Secrets and tokens stay redacted."""
        for placeholder, original in self.mapping.items():
            kind = placeholder.strip("[]").rsplit("_", 1)[0]
            if kind in _RESTORABLE:
                text = text.replace(placeholder, original)
        return text


def redact(text: str) -> Redaction:
    mapping: dict[str, str] = {}
    seen: dict[tuple[str, str], str] = {}
    counts: dict[str, int] = {}

    def make_replacer(kind: str):
        def replace(match: re.Match) -> str:
            value = match.group(0)
            key = (kind, value)
            if key not in seen:
                counts[kind] = counts.get(kind, 0) + 1
                placeholder = f"[{kind}_{counts[kind]}]"
                seen[key] = placeholder
                mapping[placeholder] = value
            return seen[key]

        return replace

    for kind, pattern in _PATTERNS:
        text = pattern.sub(make_replacer(kind), text)
    return Redaction(text=text, mapping=mapping, counts=counts)
