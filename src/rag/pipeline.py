from __future__ import annotations

from dataclasses import dataclass

import anthropic

from rag.document_loader import Document, load_all_documents
from rag.planner import PlannerResult, plan_query
from rag.reasoner import generate_answer
from rag.search import ScoredDocument, score_documents
from rag.selector import build_context


@dataclass
class PipelineResult:
    plan: PlannerResult
    scored_docs: list[ScoredDocument]
    context: str
    answer: str


class RAGPipeline:
    def __init__(
        self, client: anthropic.Anthropic, documents: list[Document] | None = None
    ):
        self.client = client
        self.documents = documents or load_all_documents()

    def run(self, question: str) -> PipelineResult:
        """Execute the full RAG pipeline for a user question."""
        # Stage 1: Plan — analyze the question
        plan = plan_query(self.client, question)

        # Stage 2: Search — score documents by relevance
        scored_docs = score_documents(self.documents, plan)

        # Stage 3: Select — build ordered context
        context = build_context(scored_docs)

        # Stage 4: Reason — generate cited answer
        answer = generate_answer(self.client, question, context)

        return PipelineResult(
            plan=plan,
            scored_docs=scored_docs,
            context=context,
            answer=answer,
        )
