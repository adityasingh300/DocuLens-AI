from io import BytesIO

import pytest
from pypdf import PdfWriter

from src.services.pdf_loader import extract_pdf
from src.utils.validators import UserError


def make_pdf(blank=True, password=None):
    writer = PdfWriter()
    if blank:
        writer.add_blank_page(width=200, height=300)
    if password:
        writer.encrypt(password)
    output = BytesIO()
    writer.write(output)
    return output.getvalue()


def test_page_extraction(sample):
    result = extract_pdf(sample, "pilot.pdf", 20)
    assert result.page_count == 3
    assert "184 visits" in result.pages[1].page_content
    assert result.pages[1].metadata["page"] == 2
    assert result.char_count == sum(len(d.page_content) for d in result.pages)


@pytest.mark.parametrize(
    ("data", "reason"),
    [
        (b"", "empty"),
        (b"hello", "header"),
        (b"%PDF-1.4 broken", "damaged"),
        (make_pdf(), "OCR"),
        (make_pdf(False), "500 pages"),
        (make_pdf(password="local"), "password-protected"),
    ],
)
def test_invalid_documents(data, reason):
    with pytest.raises(UserError, match=reason):
        extract_pdf(data, "pilot.pdf", 20)
