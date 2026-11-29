import hashlib
import re
from dataclasses import dataclass
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory

from langchain_community.document_loaders import PyPDFLoader
from langchain_core.documents import Document
from pypdf import PdfReader

from src.utils.validators import UserError, validate_upload


def fingerprint(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


@dataclass
class ParsedPDF:
    name: str
    document_id: str
    page_count: int
    char_count: int
    pages: list[Document]


def extract_pdf(data: bytes, name: str, max_mb: int) -> ParsedPDF:
    name = validate_upload(data, name, max_mb)
    doc_id = fingerprint(data)
    try:
        reader = PdfReader(BytesIO(data), strict=True)
        if reader.is_encrypted:
            raise UserError("Unlock the password-protected PDF before uploading it.")
        count = len(reader.pages)
        if not 1 <= count <= 500:
            raise UserError("Choose a PDF with between 1 and 500 pages.")
        pages = []
        chars = 0
        with TemporaryDirectory(prefix="doculens-") as folder:
            path = Path(folder) / "input.pdf"
            path.write_bytes(data)
            for doc in PyPDFLoader(str(path), mode="page").lazy_load():
                content = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", "", doc.page_content)
                content = re.sub(r"[^\S\n]+", " ", content.replace("\r", "\n"))
                content = re.sub(r"\n{3,}", "\n\n", content).strip()
                chars += len(content)
                if chars > 2_000_000:
                    raise UserError("The PDF exceeds the two-million-character processing limit.")
                if content:
                    pages.append(
                        Document(
                            page_content=content,
                            metadata={
                                "document_id": doc_id,
                                "filename": name,
                                "page": int(doc.metadata["page"]) + 1,
                            },
                        )
                    )
        if not pages:
            raise UserError("No extractable text was found. Run OCR on scanned pages and upload again.")
        return ParsedPDF(name, doc_id, count, chars, pages)
    except UserError:
        raise
    except Exception:
        raise UserError("Unable to read this PDF. It may be damaged or unsupported.") from None
