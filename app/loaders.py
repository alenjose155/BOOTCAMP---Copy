from __future__ import annotations

from pathlib import Path
from typing import List

from langchain_core.documents import Document
from pypdf import PdfReader

from .chunker import build_documents_from_text


def _read_text_file(file_path: Path) -> str:
    return file_path.read_text(encoding="utf-8", errors="ignore")


def _read_pdf_file(file_path: Path) -> str:
    reader = PdfReader(str(file_path))
    pages = []
    for page in reader.pages:
        page_text = page.extract_text() or ""
        pages.append(page_text.strip())
    return "\n\n".join(pages)


def load_documents_from_file(file_path: Path) -> List[Document]:
    suffix = file_path.suffix.lower()
    if suffix == ".txt":
        text = _read_text_file(file_path)
    elif suffix == ".pdf":
        text = _read_pdf_file(file_path)
    else:
        raise ValueError("Only .txt and .pdf files are supported")

    if not text.strip():
        return []

    return build_documents_from_text(text, file_path.name)
