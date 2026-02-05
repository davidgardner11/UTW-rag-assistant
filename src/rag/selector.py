from __future__ import annotations

from rag.search import ScoredDocument


def build_context(scored_docs: list[ScoredDocument]) -> str:
    """Format scored documents into a structured context string for the reasoner.

    Documents are ordered by relevance score (highest first) so the most
    relevant content appears earliest in the context window.
    """
    sections: list[str] = []

    for sd in scored_docs:
        doc = sd.document
        header = f"[{doc.ref_name}] {doc.title}"
        if doc.ref_name == "IT-SEC":
            header += " (DRAFT v0.9 — pending Legal review)"
        sections.append(f"--- {header} ---\n{doc.content}")

    return "\n\n".join(sections)
