import pytest
from conftest import LocalEncoder

from src.services.vector_store import DocumentIndex
from src.utils.session_manager import Workspace


def test_semantic_retrieval_and_isolation(workspace):
    result = workspace.index.retrieve("visits")
    assert len(result) == 3 and result[0][0].metadata["page"] == 2
    assert result[0][1] <= result[-1][1]
    other = DocumentIndex(LocalEncoder())
    try:
        other.add(workspace.chunks[:1], lambda _: None)
        assert len(other.retrieve("visits")) == 1
        assert other.retrieve("visits")[0][0].metadata["page"] == 1
        other.close()
        assert len(workspace.index.retrieve("visits")) == 3
    finally:
        other.close()


def test_duplicate_and_replacement(workspace, sample):
    original = workspace.index
    workspace.history.append("previous turn")
    assert not workspace.open(sample, "another-name.pdf", 20, lambda _: None)
    assert workspace.index is original and workspace.history
    assert workspace.open(sample + b"\n", "replacement.pdf", 20, lambda _: None)
    assert not workspace.history and not workspace.index and not original.count
    workspace.remove()
    assert not workspace.data and not workspace.pdf and not workspace.chunks


def test_failed_index_can_retry(sample):
    class Fails(LocalEncoder):
        def embed_documents(self, texts):
            raise TimeoutError

    ws = Workspace()
    ws.open(sample, "doc.pdf", 20, lambda _: None)
    with pytest.raises(TimeoutError):
        ws.build_index(Fails(), lambda _: None)
    assert ws.index is None and ws.chunks
    ws.build_index(LocalEncoder(), lambda _: None)
    assert ws.index.count == 3
    ws.remove()
