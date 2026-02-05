# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Overview

RAG-based knowledge assistant for Spacely Sprockets Inc. Answers employee questions using 5 internal documents, cites sources by reference name, and flags information gaps.

## Commands

```bash
uv run rag              # Start terminal assistant
uv run rag-web          # Start web UI at http://127.0.0.1:8000
uv run pytest tests/ -v # Run tests
uv pip install -e .     # Reinstall after code changes
```

Requires `ANTHROPIC_API_KEY` environment variable.

## Architecture

5-stage RAG pipeline: **Planner -> Search -> Select -> Reason -> Respond**

- `src/rag/config.py` — Model config, document reference names, system prompts
- `src/rag/document_loader.py` — Parses PDFs (pymupdf) and DOCX (python-docx) into Document dataclasses
- `src/rag/planner.py` — Claude API call that analyzes the question, identifies relevant docs and why, decides what to extract
- `src/rag/search.py` — Keyword-based relevance scoring with planner boost
- `src/rag/selector.py` — Orders documents by relevance score into context string
- `src/rag/reasoner.py` — Claude API call that generates cited answer with gap detection
- `src/rag/pipeline.py` — Orchestrates all stages
- `src/rag/main.py` — Rich terminal UI with pre-analysis, relevance bars, and formatted answer
- `src/rag/web.py` — FastAPI web server with chat UI (serves `static/index.html`)

## Document Corpus

5 documents in `../shared workshop docs/` with reference names: HANDBOOK, ENG-FAQ, EXPENSE, IT-SEC (DRAFT), SALES. Full context stuffing (no vector DB) since total corpus is ~5K tokens.
