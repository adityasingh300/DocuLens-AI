import weakref
from collections.abc import Callable
from uuid import uuid4

import chromadb
from chromadb.config import Settings as ChromaSettings
from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_core.embeddings import Embeddings

from config.settings import TOP_K


class DocumentIndex:
    """Own a random, ephemeral collection for the lifetime of one document."""

    def __init__(self, encoder: Embeddings):
        client = chromadb.EphemeralClient(settings=ChromaSettings(anonymized_telemetry=False))
        self.store = Chroma(
            collection_name=f"pdf-{uuid4().hex}",
            client=client,
            embedding_function=encoder,
            collection_configuration={"hnsw": {"space": "cosine"}},
        )
        self._cleanup = weakref.finalize(self, self.store.delete_collection)
        self.count = 0

    def add(self, chunks: list[Document], progress: Callable[[str], None]) -> None:
        for start in range(0, len(chunks), 64):
            batch = chunks[start : start + 64]
            progress(f"Generating embeddings · {start + 1}–{start + len(batch)} of {len(chunks)}")
            self.store.add_documents(batch, ids=[doc.metadata["chunk_id"] for doc in batch])
            self.count += len(batch)
            progress(f"Indexed {self.count} of {len(chunks)} chunks")

    def retrieve(self, query: str) -> list[tuple[Document, float]]:
        if not self.count:
            return []
        return self.store.similarity_search_with_score(query, k=min(TOP_K, self.count))

    def close(self) -> None:
        self._cleanup()
        self.count = 0
