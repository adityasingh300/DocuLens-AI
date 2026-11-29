import streamlit as st

from config.settings import Settings
from src.ui.chat_interface import analysis_actions, chat
from src.ui.components import ASSETS, document_header, styles, welcome
from src.ui.document_viewer import overview, preview
from src.ui.reading import find_text, notebook
from src.ui.sidebar import open_sample, request_upload, sidebar
from src.ui.source_panel import source_panel
from src.utils.logger import configure_logging
from src.utils.session_manager import Workspace

st.set_page_config(
    page_title="DocuLens AI · Document workspace",
    page_icon=str(ASSETS / "logo.svg"),
    layout="wide",
    initial_sidebar_state="auto",
)
try:
    cfg = Settings.load()
except ValueError as error:
    st.error(f"Check the settings in .env. {error}")
    st.stop()
configure_logging()
styles()
if "workspace" not in st.session_state:
    st.session_state.update(
        workspace=Workspace(), connected=False, upload_version=0, show_sources=True, view="Chat"
    )
ws = st.session_state.workspace
if "next_view" in st.session_state:
    st.session_state.view = st.session_state.pop("next_view")
sidebar(ws, cfg)
st.html('<div class="breadcrumb">DocuLens AI <span>/</span> Document workspace</div>')
if "open_error" in st.session_state:
    st.error(st.session_state.pop("open_error"))
if not ws.pdf:
    welcome(request_upload, lambda: open_sample(ws, cfg))
else:
    document_header(ws)
    view = st.segmented_control(
        "Workspace view",
        ["Chat", "Find text", "Notebook", "PDF preview", "Overview"],
        key="view",
        selection_mode="single",
        required=True,
        label_visibility="collapsed",
    )
    if view == "Overview":
        overview(ws, cfg)
        analysis_actions(ws, cfg)
    elif view == "PDF preview":
        preview(ws)
    elif view == "Find text":
        find_text(ws)
    elif view == "Notebook":
        notebook(ws)
    elif st.session_state.show_sources and ws.index:
        main, evidence = st.columns([2.1, 1], gap="large")
        with main:
            chat(ws, cfg)
        with evidence:
            with st.expander("Source explorer", expanded=True, icon=":material/bookmarks:"):
                if ws.history and ws.history[-1].answer.sources:
                    source_panel(ws.history[-1].answer.sources, "panel", ws)
                else:
                    st.caption("Retrieved passages and page references will appear here after a question.")
    else:
        chat(ws, cfg)
