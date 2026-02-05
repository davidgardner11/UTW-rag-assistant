from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

import fitz  # pymupdf
from docx import Document as DocxDocument

from rag.config import DOCS_DIR, REF_NAMES


@dataclass
class Document:
    ref_name: str
    title: str
    source_file: str
    file_type: str
    content: str


def _clean_text(text: str) -> str:
    """Collapse excessive whitespace while preserving paragraph breaks."""
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def _load_pdf(path: Path) -> str:
    doc = fitz.open(path)
    pages = [page.get_text() for page in doc]
    doc.close()
    return _clean_text("\n".join(pages))


def _load_docx(path: Path) -> str:
    doc = DocxDocument(str(path))
    paragraphs = [p.text for p in doc.paragraphs if p.text.strip()]
    return _clean_text("\n".join(paragraphs))


def load_all_documents(docs_dir: Path = DOCS_DIR) -> list[Document]:
    """Load all PDF and DOCX documents from the given directory."""
    documents: list[Document] = []

    for filename, ref_name in REF_NAMES.items():
        path = docs_dir / filename
        if not path.exists():
            raise FileNotFoundError(f"Document not found: {path}")

        ext = path.suffix.lower()
        if ext == ".pdf":
            content = _load_pdf(path)
            file_type = "PDF"
        elif ext == ".docx":
            content = _load_docx(path)
            file_type = "DOCX"
        else:
            raise ValueError(f"Unsupported file type: {ext}")

        # Derive a clean title from the filename (drop extension)
        title = path.stem

        documents.append(
            Document(
                ref_name=ref_name,
                title=title,
                source_file=filename,
                file_type=file_type,
                content=content,
            )
        )

    return documents
