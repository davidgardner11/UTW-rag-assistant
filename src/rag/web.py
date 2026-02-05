from __future__ import annotations

import asyncio
from pathlib import Path

import anthropic
import uvicorn
from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from rag.document_loader import load_all_documents
from rag.pipeline import RAGPipeline

STATIC_DIR = Path(__file__).parent / "static"

app = FastAPI(title="Spacely Sprockets Knowledge Assistant")

# Loaded at startup
pipeline: RAGPipeline | None = None
doc_ref_names: list[str] = []


class AskRequest(BaseModel):
    question: str


@app.on_event("startup")
def startup():
    global pipeline, doc_ref_names
    client = anthropic.Anthropic()
    documents = load_all_documents()
    doc_ref_names = [d.ref_name for d in documents]
    pipeline = RAGPipeline(client, documents)


@app.get("/")
def index():
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/api/docs")
def get_docs():
    return {"documents": doc_ref_names}


@app.post("/api/ask")
async def ask(req: AskRequest):
    result = await asyncio.to_thread(pipeline.run, req.question)

    return {
        "plan": {
            "core_need": result.plan.core_need,
            "relevant_documents": result.plan.relevant_documents,
            "search_terms": result.plan.search_terms,
        },
        "scored_docs": [
            {"ref_name": sd.document.ref_name, "score": sd.score}
            for sd in result.scored_docs
        ],
        "answer": result.answer,
    }


def start():
    """Entry point for `uv run rag-web`."""
    uvicorn.run(
        "rag.web:app",
        host="127.0.0.1",
        port=8000,
        reload=False,
    )


if __name__ == "__main__":
    start()
