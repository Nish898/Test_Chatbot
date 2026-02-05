"""PDF parsing helpers, reliable extraction they provide.

Validate, extract text, return metadata we will.
"""
from typing import Tuple
from pypdf import PdfReader


def parse_pdf_bytes(data: bytes) -> Tuple[str, dict]:
    """Extract text and metadata from PDF bytes, careful be."""
    reader = PdfReader(data=data)
    num_pages = len(reader.pages)
    texts: list[str] = []
    for p in reader.pages:
        texts.append(p.extract_text() or "")
    full_text = "\n\n".join(texts).strip()
    metadata = {"pages": num_pages}
    return full_text, metadata


def validate_pdf_file(filename: str, content_type: str | None, size: int, max_size: int = 5 * 1024 * 1024) -> None:
    """Validate pdf file basics: extension, content type, size, yes."""
    if not (filename.lower().endswith(".pdf") or (content_type and "pdf" in content_type)):
        raise ValueError("unsupported file type")
    if size <= 0:
        raise ValueError("empty file")
    if size > max_size:
        raise ValueError("file too large")
