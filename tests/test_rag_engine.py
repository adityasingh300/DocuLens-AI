import pytest

from src.prompts.templates import REFUSAL
from src.services.chat_service import Turn, export_chat
from src.services.rag_engine import answer_question
from src.services.summarizer import analyze_document
from src.utils.validators import UserError


def test_end_to_end_and_followup(workspace, model):
    answer = answer_question("How many visits?", workspace.index, [], model)
    assert answer.text == "Staff recorded 184 visits. [Page 2]"
    assert len(answer.sources) == 3 and all(
        s.doc.metadata["filename"] == "notes.pdf" for s in answer.sources
    )
    workspace.append(Turn("How many visits?", answer))
    followup = answer_question("How many was that?", workspace.index, workspace.history, model)
    assert followup.text == answer.text
    assert "184 visits" in model.calls[2][1].content
    assert "recent_conversation" not in str(model.calls[-1])
    assert model.rewrite in model.calls[-1][1].content
    exported = export_chat("notes.pdf", workspace.history)
    assert answer.text in exported and "184 visits across 12 pilot evenings" in exported


def test_unrelated_guard(workspace, model):
    model.unrelated = True
    result = answer_question("What is the orbit of Mars?", workspace.index, [], model)
    assert result.text == REFUSAL and len(model.calls) == 1


def test_optional_guard(workspace, model):
    answer_question("visits?", workspace.index, [], model, verify=False)
    assert len(model.calls) == 1


def test_no_index_and_empty_question(model):
    for query in ("", "test", "a" * 3001):
        with pytest.raises(UserError):
            answer_question(query, None, [], model)


def test_full_document_analysis(workspace, model):
    result = analyze_document("Summarize", workspace.chunks, model, lambda _: None)
    assert "[Page 2]" in result.text and result.sources[0].page == 2
    assert all(doc.metadata["chunk_id"] in model.calls[0][-1].content for doc in workspace.chunks)
