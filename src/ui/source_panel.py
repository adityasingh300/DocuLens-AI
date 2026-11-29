import streamlit as st

from src.services.rag_engine import Source
from src.ui.components import go_to_page
from src.ui.reading import save_button


def source_panel(sources: list[Source], prefix: str, ws):
    for source in sources:
        with st.container(border=True):
            st.markdown(f"**{source.id}**  ·  Page {source.page}")
            st.text(source.doc.metadata["filename"])
            st.text(source.doc.page_content[:200] + ("…" if len(source.doc.page_content) > 200 else ""))
            with st.expander("Full passage"):
                st.text(source.doc.page_content)
                if source.distance is not None:
                    st.caption(f"Cosine distance {source.distance:.3f} · lower is closer")
            st.button(
                "View page",
                key=f"{prefix}_{source.id}",
                icon=":material/open_in_new:",
                on_click=go_to_page,
                args=(source.page,),
            )
            save_button(ws, source.page, source.doc.page_content, f"save_{prefix}_{source.id}")
