from __future__ import annotations

import json
from dataclasses import dataclass

import anthropic

from rag.config import DOC_DESCRIPTIONS, MODEL, PLANNER_SYSTEM_PROMPT


@dataclass
class PlannerResult:
    core_need: str
    relevant_documents: list[dict]  # [{"ref_name": ..., "why": ..., "extract": ...}]
    search_terms: list[str]
    raw_json: dict


def plan_query(client: anthropic.Anthropic, question: str) -> PlannerResult:
    """Analyze a user question and determine which documents are relevant."""
    doc_desc_text = "\n".join(
        f"- [{ref}] {desc}" for ref, desc in DOC_DESCRIPTIONS.items()
    )
    system = PLANNER_SYSTEM_PROMPT.format(doc_descriptions=doc_desc_text)

    response = client.messages.create(
        model=MODEL,
        max_tokens=1024,
        system=system,
        messages=[{"role": "user", "content": question}],
    )

    text = response.content[0].text.strip()

    # Parse JSON — handle potential markdown fences
    if text.startswith("```"):
        text = text.split("\n", 1)[1].rsplit("```", 1)[0].strip()

    data = json.loads(text)

    return PlannerResult(
        core_need=data.get("core_need", ""),
        relevant_documents=data.get("relevant_documents", []),
        search_terms=data.get("search_terms", []),
        raw_json=data,
    )
