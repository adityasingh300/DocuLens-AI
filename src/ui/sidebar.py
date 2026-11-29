from pathlib import Path

import streamlit as st

from src.services.chat_service import export_chat
from src.services.embedding_service import check_connection, embeddings
from src.ui.components import brand
from src.utils.helpers import file_size
from src.utils.logger import friendly_error


def reset_view(view="Chat"):
    st.session_state["view"] = view
    st.session_state["page"] = 1


def open_sample(ws, cfg):
    try:
        path = Path(__file__).resolve().parents[2] / "sample_data" / "sample_document.pdf"
        ws.open(path.read_bytes(), path.name, cfg.max_mb, lambda _: None)
        st.session_state.upload_version += 1
        reset_view("Find text")
        ws.search_phrase = "visits"
    except Exception as error:
        st.session_state.open_error = friendly_error(error)


def request_upload():
    st.session_state["upload_dialog"] = True


def index_pdf(ws, cfg):
    progress = st.empty()
    try:
        ws.build_index(embeddings(cfg), progress.info)
    except Exception as error:
        st.error(friendly_error(error))
        return False
    finally:
        progress.empty()
    return True


def receive(file, ws, cfg):
    progress = st.empty()
    try:
        changed = ws.open(file.getvalue(), file.name, cfg.max_mb, progress.info)
        if changed:
            reset_view("Chat" if st.session_state.connected else "Find text")
            st.session_state.upload_version += 1
        if st.session_state.connected and not ws.index:
            if not index_pdf(ws, cfg):
                return False
        return True
    except Exception as error:
        st.error(friendly_error(error))
        return False
    finally:
        progress.empty()


@st.dialog("Open a PDF")
def upload_dialog(ws, cfg):
    st.caption(f"Choose one text-based PDF, up to {cfg.max_mb} MB.")
    file = st.file_uploader("Select a PDF", type="pdf", key="dialog_pdf", max_upload_size=cfg.max_mb)
    if st.button("Open document", disabled=file is None, type="primary") and receive(file, ws, cfg):
        st.rerun()


def sidebar(ws, cfg):
    with st.sidebar:
        brand()
        st.button("New document", icon=":material/add:", width="stretch", on_click=request_upload)
        st.divider()
        st.markdown("**Document library**")
        key = f"upload_{st.session_state.upload_version}"
        file = st.file_uploader(
            "Upload PDF", type="pdf", key=key, max_upload_size=cfg.max_mb, label_visibility="collapsed"
        )
        if file and st.session_state.get("handled_upload") != file.file_id:
            st.session_state.handled_upload = file.file_id
            if receive(file, ws, cfg):
                st.rerun()
        if ws.pdf:
            st.text(ws.pdf.name)
            st.caption(f"{file_size(len(ws.data))} · {ws.pdf.page_count} pages · {len(ws.chunks)} chunks")
            st.caption("● Ready to chat" if ws.index else "● Extracted · awaiting indexing")
            if (
                not ws.index
                and st.button(
                    "Index document",
                    disabled=not st.session_state.connected,
                    icon=":material/hub:",
                    width="stretch",
                )
                and index_pdf(ws, cfg)
            ):
                st.rerun()
            if st.button("Remove document", icon=":material/delete_outline:", width="stretch"):
                ws.remove()
                st.session_state.upload_version += 1
                reset_view()
                st.rerun()
        else:
            st.caption("No document uploaded")
        if ws.history:
            st.divider()
            st.markdown("**Conversation**")
            st.button(
                "Clear conversation",
                icon=":material/chat_bubble_outline:",
                width="stretch",
                disabled=not ws.history,
                on_click=ws.history.clear,
            )
            st.download_button(
                "Export chat",
                export_chat(ws.pdf.name if ws.pdf else "", ws.history),
                file_name="doculens-chat.md",
                mime="text/markdown",
                icon=":material/download:",
                width="stretch",
                disabled=not ws.history,
            )
        st.divider()
        with st.expander("Workspace settings", icon=":material/tune:"):
            st.toggle("Show source explorer", key="show_sources")
            st.caption(f"Chat · {cfg.model}")
            st.caption(f"Embeddings · {cfg.embedding}")
            st.caption("1,000 characters per chunk · 200 overlap · top 3 passages")
            st.caption("Appearance · Choose Light, Dark or System in the top-right app menu → Settings.")
        st.caption(
            "● OpenAI connected"
            if st.session_state.connected
            else ("○ Key configured · unverified" if cfg.api_key else "○ API key required")
        )
        if cfg.api_key and not st.session_state.connected and st.button("Verify connection"):
            try:
                check_connection(cfg)
                st.session_state.connected = True
                st.rerun()
            except Exception as error:
                st.error(friendly_error(error))
        if not cfg.api_key:
            st.caption("Set OPENAI_API_KEY in .env and restart to enable AI features.")
        with st.expander("Privacy", icon=":material/lock:"):
            st.caption(
                "PDFs and vectors are held locally during this session. Indexing sends document text "
                "to OpenAI. Questions, recent conversation context and excerpts are sent for answers. "
                "Whole-document analysis sends all chunks in batches. API usage may incur charges."
            )
    if st.session_state.pop("upload_dialog", False):
        upload_dialog(ws, cfg)
