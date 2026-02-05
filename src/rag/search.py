from __future__ import annotations

from dataclasses import dataclass

from rag.document_loader import Document
from rag.planner import PlannerResult


@dataclass
class ScoredDocument:
    document: Document
    score: float


def score_documents(
    documents: list[Document], plan: PlannerResult
) -> list[ScoredDocument]:
    """Score and rank documents by relevance to the planner's analysis."""
    planner_refs = {d["ref_name"] for d in plan.relevant_documents}
    terms = [t.lower() for t in plan.search_terms]

    scored: list[ScoredDocument] = []
    for doc in documents:
        content_lower = doc.content.lower()

        # Keyword hit score: count how many search terms appear
        term_hits = sum(1 for t in terms if t in content_lower) if terms else 0
        term_score = term_hits / max(len(terms), 1)

        # Planner boost: if the planner identified this doc as relevant
        planner_boost = 0.4 if doc.ref_name in planner_refs else 0.0

        score = round(min(term_score * 0.6 + planner_boost, 1.0), 2)
        scored.append(ScoredDocument(document=doc, score=score))

    scored.sort(key=lambda s: s.score, reverse=True)
    return scored
