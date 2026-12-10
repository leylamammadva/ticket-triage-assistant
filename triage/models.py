from __future__ import annotations

from pydantic import BaseModel, Field

# Each category points at the knowledge-base article that normally covers it.
CATEGORY_TO_KB = {
    "connectivity": "KB-001",
    "performance": "KB-002",
    "authentication": "KB-003",
    "browser": "KB-004",
    "windows-service": "KB-005",
    "storage": "KB-006",
    "permissions": "KB-007",
    "certificate": "KB-008",
    "database": "KB-009",
}
CATEGORIES = [*CATEGORY_TO_KB, "other"]
PRIORITIES = ["Urgent", "High", "Normal"]


class LLMOutput(BaseModel):
    """What the model is allowed to return. Everything is validated afterwards."""

    category: str
    summary: str
    evidence: list[str] = Field(default_factory=list)
    questions: list[str] = Field(default_factory=list)
    article_ids: list[str] = Field(default_factory=list)
    draft_reply: str


class ArticleHit(BaseModel):
    id: str
    title: str
    score: float


class TriageReport(BaseModel):
    mode: str  # "rules-only" or "llm"
    category: str
    category_source: str  # "rules" or "llm"
    priority: str
    priority_reasons: list[str]
    articles: list[ArticleHit]
    summary: str | None = None
    evidence: list[str] = Field(default_factory=list)
    questions: list[str] = Field(default_factory=list)
    draft_reply: str | None = None
    warnings: list[str] = Field(default_factory=list)
