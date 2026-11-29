from pathlib import Path
from types import SimpleNamespace

import pytest
from langchain_core.embeddings import Embeddings

from src.services.rag_engine import Block, Draft, Evidence
from src.utils.session_manager import Workspace


class LocalEncoder(Embeddings):
    """Small deterministic vocabulary for offline retrieval checks."""

    def embed_documents(self, texts):
        return [self.embed_query(t) for t in texts]

    def embed_query(self, text):
        return [float(text.lower().count(word)) for word in ("visits", "scope", "lamps")] + [0.1]


class ScriptedModel:
    def __init__(self):
        self.calls = []
        self.quote = "Staff counted 184 visits across 12 pilot evenings."
        self.rewrite = "How many visits were recorded?"
        self.unrelated = False

    def invoke(self, messages):
        self.calls.append(messages)
        return SimpleNamespace(content=self.rewrite)

    def with_structured_output(self, schema, **options):
        def invoke(messages):
            import json

            self.calls.append(messages)
            ctx = json.loads(messages[-1].content)["document_context"]
            source_id = next((s["source_id"] for s in ctx if self.quote in s["text"]), "")
            evidence = Evidence(source_id=source_id, quote=self.quote)
            if schema is Evidence:
                return Evidence(source_id="", quote="") if self.unrelated else evidence
            assert schema is Draft
            return Draft(blocks=[Block(markdown="Staff recorded 184 visits.", evidence=[evidence])])

        return SimpleNamespace(invoke=invoke)


@pytest.fixture
def sample():
    return (Path(__file__).resolve().parents[1] / "sample_data/sample_document.pdf").read_bytes()


@pytest.fixture
def workspace(sample):
    state = Workspace()
    state.open(sample, "notes.pdf", 20, lambda _: None)
    state.build_index(LocalEncoder(), lambda _: None)
    yield state
    state.remove()


@pytest.fixture
def model():
    return ScriptedModel()
