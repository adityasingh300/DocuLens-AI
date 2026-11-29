from base64 import b64encode
from html import escape
from pathlib import Path

import streamlit as st

ASSETS = Path(__file__).resolve().parents[2] / "assets"


def go_to_page(page: int):
    st.session_state.page = page
    st.session_state.view = "PDF preview"


def styles():
    st.html("<style>" + (ASSETS / "styles.css").read_text(encoding="utf-8") + "</style>")


def asset_image(filename: str) -> str:
    encoded = b64encode((ASSETS / filename).read_bytes()).decode("ascii")
    return f'<img alt="" src="data:image/svg+xml;base64,{encoded}">'


def brand():
    st.html(
        f'<div class="brand">{asset_image("logo.svg")}<div><strong>DocuLens AI</strong>'
        "<small>Intelligent PDF Assistant</small></div></div>"
    )


def document_header(ws):
    status = "Indexed for chat" if ws.index else "Local reading"
    st.html(
        f'<header class="document-head"><div class="document-meta"><span class="dot"></span>'
        f"{status} &nbsp; / &nbsp; {ws.pdf.page_count} pages &nbsp; / &nbsp; "
        f"{len(ws.clippings)} saved</div><h1>{escape(ws.pdf.name)}</h1></header>"
    )


def welcome(upload, open_sample):
    with st.container(key="welcome"):
        theme = "dark" if st.context.theme.type == "dark" else "light"
        st.html(
            f'<div class="hero hero-{theme}"><div><h1>Turn your documents<br>into conversations.</h1>'
            "<p>Ask questions, explore key insights and follow each answer back to the page. "
            "Save the passages that matter as you read.</p></div>"
            f"{asset_image('document-study.svg')}</div>"
        )
        with st.container(horizontal=True, key="welcome_actions"):
            st.button(
                "Upload your first PDF", icon=":material/upload_file:", type="primary", on_click=upload
            )
            st.button("Open sample PDF", icon=":material/menu_book:", on_click=open_sample)
    st.subheader("Inside the workspace")
    cards = [
        ("forum", "Chat with Documents", "Ask a question and follow the answer to the original passage."),
        ("subject", "Intelligent Summarization", "Read the main points from every text-bearing page."),
        ("search", "Semantic Search", "Find related ideas with AI or look up exact phrases locally."),
        ("bookmarks", "Verified Source References", "Keep cited passages and your own notes together."),
    ]
    for start in (0, 2):
        for column, (icon, title, description) in zip(st.columns(2), cards[start : start + 2]):
            with column.container(border=True):
                st.markdown(f":violet[:material/{icon}:] &nbsp; **{title}**")
                st.caption(description)
