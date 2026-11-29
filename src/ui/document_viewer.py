from threading import Lock

import pypdfium2 as pdfium
import streamlit as st

from src.ui.components import go_to_page
from src.utils.helpers import file_size

# PDFium is process-global and does not support concurrent rendering calls.
_RENDER_LOCK = Lock()


def preview(ws):
    st.subheader("PDF preview")
    current = st.session_state.get("page", 1)
    with st.container(horizontal=True, vertical_alignment="bottom"):
        st.button(
            "Previous",
            disabled=current == 1,
            icon=":material/chevron_left:",
            on_click=go_to_page,
            args=(current - 1,),
        )
        page = st.number_input(
            "Page", min_value=1, max_value=ws.pdf.page_count, step=1, key="page", width=105
        )
        st.button(
            "Next",
            disabled=current >= ws.pdf.page_count,
            icon=":material/chevron_right:",
            on_click=go_to_page,
            args=(current + 1,),
        )
    st.caption(f"Page {page} of {ws.pdf.page_count} · {ws.pdf.name}")
    mode = st.radio(
        "Page format", ["Original page", "Extracted text"], horizontal=True, label_visibility="collapsed"
    )
    if mode == "Extracted text":
        content = next((d.page_content for d in ws.pdf.pages if d.metadata["page"] == page), "")
        st.text(content or "This page contains no extractable text.")
    else:
        render_page(ws, page)
    st.download_button(
        "Download original PDF", ws.data, ws.pdf.name, "application/pdf", icon=":material/download:"
    )


def render_page(ws, page):
    try:
        with _RENDER_LOCK, pdfium.PdfDocument(ws.data) as pdf:
            sheet = pdf[page - 1]
            scale = min(2.0, 1500 / max(sheet.get_size()))
            bitmap = sheet.render(scale=scale)
            try:
                image = bitmap.to_pil().copy()
            finally:
                bitmap.close()
                sheet.close()
        st.image(image, width="stretch")
    except Exception:
        st.warning("This page could not be rendered. Download the original PDF to view it.")


def overview(ws, cfg):
    st.subheader("Document overview")
    st.text(ws.pdf.name)
    for col, (label, value) in zip(
        st.columns(3),
        [
            ("Pages", ws.pdf.page_count),
            ("Prepared chunks", len(ws.chunks)),
            ("File size", file_size(len(ws.data))),
        ],
    ):
        col.metric(label, value)
    st.table(
        {
            "Property": [
                "Extracted characters",
                "Indexed chunks",
                "Embedding model",
                "Language model",
                "Processing time",
                "Status",
            ],
            "Value": [
                f"{ws.pdf.char_count:,}",
                str(ws.index.count if ws.index else 0),
                cfg.embedding,
                cfg.model,
                f"{ws.seconds:.2f} seconds",
                "Ready to chat" if ws.index else "Awaiting indexing",
            ],
        }
    )
