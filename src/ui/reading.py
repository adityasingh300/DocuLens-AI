from html import escape

import streamlit as st

from src.services.reading import Clipping, clipping_id, export_notebook, find_pages
from src.ui.components import go_to_page


def save_button(ws, page: int, passage: str, key: str):
    identity = clipping_id(page, passage)
    saved = identity in ws.clippings
    st.button(
        "Saved to notebook" if saved else "Save passage",
        key=key,
        icon=":material/bookmark:" if saved else ":material/bookmark_add:",
        disabled=saved,
        on_click=ws.clippings.setdefault,
        args=(identity, Clipping(page, passage)),
    )


def find_text(ws):
    st.subheader("Find text")
    st.caption("Search for a word or phrase across the extracted pages. Searches run locally.")
    doc_id = ws.pdf.document_id
    query_key = f"find_{doc_id}"
    if query_key not in st.session_state:
        st.session_state[query_key] = ws.search_phrase
    phrase = st.text_input("Word or phrase", max_chars=160, placeholder="Search this PDF…", key=query_key)
    ws.search_phrase = phrase
    if not phrase.strip():
        st.caption("Each result shows the first match on that page and the number of occurrences.")
        return
    results = find_pages(ws.pdf.pages, phrase)
    if not results:
        st.info("No matches. Try a shorter phrase or check the spelling.")
        return
    total = sum(hit.count for hit in results)
    st.caption(
        f"{total} {'match' if total == 1 else 'matches'} across {len(results)} "
        f"{'page' if len(results) == 1 else 'pages'}"
    )
    windows = (len(results) + 5) // 6
    start = 0
    if windows > 1:
        window = st.selectbox(
            "Result pages",
            range(windows),
            key=f"window_{doc_id}_{phrase}",
            format_func=lambda i: f"Results {i * 6 + 1}–{min(i * 6 + 6, len(results))}",
        )
        start = window * 6
    for hit in results[start : start + 6]:
        with st.container(border=True):
            st.markdown(
                f"**Page {hit.page}** &nbsp; · &nbsp; {hit.count} "
                f"{'match' if hit.count == 1 else 'matches'}"
            )
            st.html(
                f'<p class="excerpt">{escape(hit.before)}<mark>{escape(hit.match)}</mark>'
                f"{escape(hit.after)}</p>"
            )
            with st.container(horizontal=True):
                st.button(
                    "View page",
                    key=f"find_page_{hit.page}",
                    on_click=go_to_page,
                    args=(hit.page,),
                    icon=":material/description:",
                )
                save_button(ws, hit.page, hit.excerpt, f"save_find_{hit.page}")


def notebook(ws):
    st.subheader("Reading notebook")
    if not ws.clippings:
        st.info("Save a passage from Find text or a chat source to start your notebook.")
        st.button(
            "Find a passage",
            icon=":material/search:",
            on_click=st.session_state.update,
            args=({"view": "Find text"},),
        )
        return
    st.caption(
        "Your notes stay with this document for the session. Export a copy before closing or replacing it."
    )
    for identity, clip in ws.clippings.items():
        with st.container(border=True):
            st.markdown(f"**Page {clip.page}**")
            st.text(clip.passage)
            note_key = f"note_{ws.pdf.document_id}_{identity}"
            st.text_area(
                "Your note",
                value=clip.note,
                key=note_key,
                max_chars=2000,
                placeholder="What do you want to remember?",
                on_change=_update_note,
                args=(clip, note_key),
            )
            with st.container(horizontal=True):
                st.button(
                    "View page",
                    key=f"note_page_{identity}",
                    icon=":material/description:",
                    on_click=go_to_page,
                    args=(clip.page,),
                )
                st.button(
                    "Remove passage",
                    key=f"remove_{identity}",
                    icon=":material/bookmark_remove:",
                    on_click=ws.clippings.pop,
                    args=(identity,),
                )
    st.download_button(
        "Export notebook",
        export_notebook(ws.pdf.name, list(ws.clippings.values())),
        file_name=f"{ws.pdf.name[:-4]}-notebook.md",
        mime="text/markdown",
        icon=":material/download:",
        type="primary",
    )


def _update_note(clip: Clipping, widget_key: str):
    clip.note = st.session_state[widget_key]
