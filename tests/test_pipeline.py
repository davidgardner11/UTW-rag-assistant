"""Tests for the RAG pipeline components."""

from rag.document_loader import load_all_documents
from rag.planner import PlannerResult
from rag.search import score_documents


def test_load_all_documents():
    """All 5 documents load with correct ref names and non-empty content."""
    docs = load_all_documents()
    assert len(docs) == 5

    ref_names = {d.ref_name for d in docs}
    assert ref_names == {"HANDBOOK", "ENG-FAQ", "EXPENSE", "IT-SEC", "SALES"}

    for doc in docs:
        assert doc.content.strip(), f"{doc.ref_name} has empty content"
        assert doc.title, f"{doc.ref_name} has no title"
        assert doc.file_type in ("PDF", "DOCX"), f"{doc.ref_name} unexpected type"


def test_search_scoring_remote_work():
    """Documents about remote work should rank HANDBOOK highest."""
    docs = load_all_documents()
    plan = PlannerResult(
        core_need="Remote work policy",
        relevant_documents=[{"ref_name": "HANDBOOK", "why": "", "extract": ""}],
        search_terms=["remote work", "work from home", "WFH"],
        raw_json={},
    )

    scored = score_documents(docs, plan)
    # HANDBOOK should be first (has planner boost + likely keyword hits)
    assert scored[0].document.ref_name == "HANDBOOK"
    assert scored[0].score > 0


def test_search_scoring_expense():
    """Expense questions should rank EXPENSE highest."""
    docs = load_all_documents()
    plan = PlannerResult(
        core_need="Expense approval",
        relevant_documents=[{"ref_name": "EXPENSE", "why": "", "extract": ""}],
        search_terms=["expense", "approval", "reimbursement", "budget"],
        raw_json={},
    )

    scored = score_documents(docs, plan)
    assert scored[0].document.ref_name == "EXPENSE"
    assert scored[0].score > 0


def test_search_scoring_no_matches():
    """When no terms match and no planner boost, all scores should be 0."""
    docs = load_all_documents()
    plan = PlannerResult(
        core_need="Unrelated",
        relevant_documents=[],
        search_terms=["xyzzy_nonexistent_term"],
        raw_json={},
    )

    scored = score_documents(docs, plan)
    for sd in scored:
        assert sd.score == 0
