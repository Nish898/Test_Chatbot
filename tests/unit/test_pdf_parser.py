"""Unit tests for PDF parser, sample PDF used they are."""
import os
from app.pdf_parser import parse_pdf_bytes, validate_pdf_file


def make_sample_pdf(path: str):
    # Create a minimal PDF file in tests/data
    from reportlab.pdfgen import canvas

    os.makedirs(os.path.dirname(path), exist_ok=True)
    c = canvas.Canvas(path)
    c.drawString(100, 750, "Hello PDF")
    c.showPage()
    c.save()


def test_parse_pdf(tmp_path):
    sample = tmp_path / "sample.pdf"
    try:
        make_sample_pdf(str(sample))
    except Exception:
        # If reportlab missing, simple skip
        return
    data = sample.read_bytes()
    text, meta = parse_pdf_bytes(data)
    assert "Hello PDF" in text
    assert meta.get("pages", 0) >= 1


def test_validate_pdf_errors():
    try:
        validate_pdf_file("file.txt", "text/plain", 10)
        assert False, "should have raised"
    except ValueError:
        pass
