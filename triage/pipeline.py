from __future__ import annotations

from pathlib import Path

from . import grounding
from .kb import Index, load_articles
from .llm import LLM, build_prompt, parse_output
from .models import CATEGORIES, CATEGORY_TO_KB, ArticleHit, TriageReport
from .redact import redact
from .rules import compute_priority, suggest_category


def load_index(kb_dir: Path) -> Index:
    articles = load_articles(kb_dir)
    if not articles:
        raise FileNotFoundError(f"no KB-*.md articles found in {kb_dir}")
    return Index(articles)


def triage(ticket_text: str, index: Index, llm: LLM | None = None) -> TriageReport:
    """Triage one ticket.

    Code decides: priority, candidate articles, and the fallback category.
    The model (optional) drafts the summary, questions and reply, and every part
    of its answer is checked before it is shown.
    """
    redaction = redact(ticket_text)
    priority, reasons = compute_priority(ticket_text)
    rule_category = suggest_category(ticket_text)

    hits = index.search(redaction.text, top_n=3)
    # The article a category normally maps to is always a candidate.
    expected = CATEGORY_TO_KB.get(rule_category)
    if expected and expected not in {h.id for h in hits}:
        article = next((a for a in index.articles if a.id == expected), None)
        if article:
            hits = [*hits[:2], ArticleHit(id=article.id, title=article.title, score=0.0)]

    report = TriageReport(
        mode="rules-only",
        category=rule_category,
        category_source="rules",
        priority=priority,
        priority_reasons=reasons,
        articles=hits,
    )
    if llm is None:
        return report

    candidates = {a.id: a for a in index.articles if a.id in {h.id for h in hits}}
    prompt = build_prompt(
        redaction.text, [(a.id, a.title, a.symptom) for a in candidates.values()]
    )
    try:
        output = parse_output(llm.complete(prompt))
    except Exception as exc:  # network errors, bad JSON, bad schema: all fall back to rules
        report.warnings.append(f"model step failed, showing rules-only result: {exc}")
        return report

    report.mode = "llm"
    if output.category in CATEGORIES:
        if output.category != rule_category:
            report.warnings.append(
                f"model category '{output.category}' differs from rules category '{rule_category}'; check it"
            )
        report.category, report.category_source = output.category, "llm"
    else:
        report.warnings.append(f"model returned unknown category '{output.category}'; kept '{rule_category}'")

    report.evidence, evidence_warnings = grounding.check_evidence(output.evidence, ticket_text)
    cited, id_warnings = grounding.check_article_ids(output.article_ids, set(candidates))
    if cited:
        order = {c: i for i, c in enumerate(cited)}
        report.articles = sorted(report.articles, key=lambda h: order.get(h.id, len(order)))
    report.warnings += evidence_warnings + id_warnings + grounding.check_reply(output.draft_reply)
    report.summary = redaction.restore(output.summary)
    report.questions = [redaction.restore(q) for q in output.questions]
    report.draft_reply = redaction.restore(output.draft_reply)
    return report
