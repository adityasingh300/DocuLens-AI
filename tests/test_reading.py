from pathlib import Path

from langchain_core.documents import Document
from streamlit.testing.v1 import AppTest

from src.services.reading import Clipping, clipping_id, export_notebook, find_pages
from src.utils.session_manager import Workspace

APP = Path(__file__).resolve().parents[1] / "app.py"


def test_search_counts_physical_pages_and_keeps_exact_spans():
    pages = [
        Document(page_content="Line one: A+B\n budget. Later a+b budget!", metadata={"page": 3}),
        Document(page_content="Elsewhere A+B budget.", metadata={"page": 7}),
    ]
    hits = find_pages(pages, "  a+b   budget ")
    assert [(hit.page, hit.count) for hit in hits] == [(3, 2), (7, 1)]
    assert hits[0].match == "A+B\n budget" and hits[0].excerpt in pages[0].page_content
    assert not find_pages(pages, "  ") and not find_pages(pages, "/*")


def test_exports_keep_notes_and_literal_document_text():
    clip = Clipping(7, "<img src=x>\n# a heading", "My observation\nSecond line")
    md = export_notebook("notes.pdf", [clip])
    assert "## Page 7\n" in md and "    <img src=x>\n    # a heading" in md
    assert "    My observation\n    Second line" in md
    assert clipping_id(7, clip.passage) != clipping_id(3, clip.passage)


def test_notebook_session_lifecycle(sample):
    ws = Workspace()
    ws.open(sample, "first.pdf", 20, lambda _: None)
    clip = Clipping(1, "Scope")
    ws.clippings[clipping_id(1, clip.passage)] = clip
    ws.search_phrase = "scope"
    assert not Workspace().clippings
    assert not ws.open(sample, "copy.pdf", 20, lambda _: None)
    assert ws.clippings and ws.search_phrase == "scope"
    assert ws.open(sample + b"\n", "other.pdf", 20, lambda _: None)
    assert not ws.clippings and not ws.search_phrase


def test_sample_to_notebook_and_preview(monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "")
    app = AppTest.from_file(str(APP), default_timeout=30).run()
    next(b for b in app.button if b.label == "Open sample PDF").click().run()
    ws = app.session_state["workspace"]
    assert ws.pdf and ws.index is None and ws.search_phrase == "visits"
    app.button(key="save_find_2").click().run()
    assert app.button(key="save_find_2").disabled and len(ws.clippings) == 1
    app.segmented_control(key="view").set_value("Notebook").run()
    app.text_area[0].set_value("Check visit counts").run()
    assert next(iter(ws.clippings.values())).note == "Check visit counts"
    next(b for b in app.button if b.label == "View page").click().run()
    assert app.number_input(key="page").value == 2 and not app.exception
