from pathlib import Path

from streamlit.testing.v1 import AppTest

from src.services.chat_service import Turn
from src.services.rag_engine import answer_question

APP = Path(__file__).resolve().parents[1] / "app.py"


def test_chat_sources_navigation_and_reset(workspace, model, monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "")
    app = AppTest.from_file(str(APP), default_timeout=20).run()
    assert not app.exception
    workspace.append(Turn("How many visits?", answer_question("visits?", workspace.index, [], model)))
    app.session_state["workspace"] = workspace
    app.run()
    assert not app.exception
    assert any("[Page 2]" in item.value for item in app.markdown)
    app.button(key="panel_S1").click().run()
    assert not app.exception
    assert app.number_input(key="page").value == 2
    next(b for b in app.button if b.label == "Clear conversation").click().run()
    assert not workspace.history
    next(b for b in app.button if b.label == "Remove document").click().run()
    assert not app.exception and workspace.pdf is None
