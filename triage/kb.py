"""Load knowledge-base articles and rank them against a ticket (BM25)."""

from __future__ import annotations

import math
import re
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

from .models import ArticleHit

_STOP = set(
    "a an and are as at be but by can could do does for from had has have how i if in into is it its "
    "my no not of on or our please so that the their them there they this to was we were what when "
    "which who will with you your hi hello thanks thank".split()
)


def tokenize(text: str) -> list[str]:
    words = re.findall(r"[a-z0-9]+", text.lower())
    return [w for w in words if w not in _STOP and len(w) > 1]


@dataclass
class Article:
    id: str
    title: str
    symptom: str
    text: str


def _section(body: str, name: str) -> str:
    match = re.search(rf"^## {name}\n(.*?)(?=^## |\Z)", body, re.DOTALL | re.MULTILINE)
    return match.group(1).strip() if match else ""


def load_articles(directory: Path) -> list[Article]:
    articles = []
    for path in sorted(Path(directory).glob("KB-*.md")):
        raw = path.read_text(encoding="utf-8")
        match = re.match(r"^---\n(.*?)\n---\n(.*)$", raw, re.DOTALL)
        if not match:
            continue
        meta = dict(
            line.split(":", 1) for line in match.group(1).splitlines() if ":" in line
        )
        meta = {k.strip(): v.strip() for k, v in meta.items()}
        body = match.group(2)
        symptom = _section(body, "Symptom")
        cause = _section(body, "Cause")
        env = _section(body, "Environment")
        # Title and symptom describe how customers phrase the problem: weight them.
        text = " ".join([meta["title"]] * 3 + [symptom] * 2 + [cause, env])
        articles.append(Article(meta["id"], meta["title"], symptom, text))
    return articles


class Index:
    def __init__(self, articles: list[Article], k1: float = 1.5, b: float = 0.75):
        self.articles = articles
        self.k1, self.b = k1, b
        self.docs = [Counter(tokenize(a.text)) for a in articles]
        self.lengths = [sum(d.values()) for d in self.docs]
        self.avg_len = sum(self.lengths) / max(len(self.lengths), 1)
        n = len(articles)
        df: Counter = Counter()
        for doc in self.docs:
            df.update(doc.keys())
        self.idf = {t: math.log(1 + (n - c + 0.5) / (c + 0.5)) for t, c in df.items()}

    def search(self, query: str, top_n: int = 3) -> list[ArticleHit]:
        terms = tokenize(query)
        hits = []
        for article, doc, length in zip(self.articles, self.docs, self.lengths):
            score = 0.0
            for term in terms:
                if term not in doc:
                    continue
                tf = doc[term]
                denom = tf + self.k1 * (1 - self.b + self.b * length / self.avg_len)
                score += self.idf[term] * tf * (self.k1 + 1) / denom
            if score > 0:
                hits.append(ArticleHit(id=article.id, title=article.title, score=round(score, 3)))
        hits.sort(key=lambda h: (-h.score, h.id))
        return hits[:top_n]
