from collections.abc import Callable
from dataclasses import dataclass, field
from time import perf_counter

from langchain_core.documents import Document
from langchain_core.embeddings import Embeddings

from src.services.chat_service import Turn
from src.services.pdf_loader import ParsedPDF, extract_pdf, fingerprint
from src.services.reading import Clipping
from src.services.text_processor import split_pages
from src.services.vector_store import DocumentIndex
from src.utils.validators import validate_upload


@dataclass
class Workspace:
    pdf: ParsedPDF | None = None
    data: bytes = b""
    chunks: list[Document] = field(default_factory=list)
    index: DocumentIndex | None = None
    history: list[Turn] = field(default_factory=list)
    seconds: float = 0.0
    search_phrase: str = ""
    clippings: dict[str, Clipping] = field(default_factory=dict)

    def remove(self):
        if self.index:
            self.index.close()
        self.pdf, self.index, self.data, self.seconds = None, None, b"", 0
        self.chunks.clear()
        self.history.clear()
        self.clippings.clear()
        self.search_phrase = ""

    def open(self, data: bytes, name: str, max_mb: int, progress: Callable[[str], None]) -> bool:
        validate_upload(data, name, max_mb)
        if self.pdf and self.pdf.document_id == fingerprint(data):
            return False
        start = perf_counter()
        progress("Extracting text")
        pdf = extract_pdf(data, name, max_mb)
        progress("Preparing document chunks")
        chunks = split_pages(pdf.pages)
        self.remove()
        self.pdf, self.data, self.chunks = pdf, data, chunks
        self.seconds = perf_counter() - start
        return True

    def build_index(self, encoder: Embeddings, progress: Callable[[str], None]) -> None:
        if self.index or not self.chunks:
            return
        start = perf_counter()
        index = DocumentIndex(encoder)
        try:
            index.add(self.chunks, progress)
        except BaseException:
            index.close()
            raise
        self.index = index
        self.seconds += perf_counter() - start

    def append(self, turn: Turn) -> None:
        self.history.append(turn)
        del self.history[:-40]
