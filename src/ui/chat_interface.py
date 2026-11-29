import streamlit as st

from src.services.chat_service import Turn
from src.services.embedding_service import chat_model
from src.services.rag_engine import answer_question
from src.services.summarizer import analyze_document
from src.ui.source_panel import source_panel
from src.utils.logger import friendly_error

ACTIONS = {
    "Generate summary": "Summarize the main points of this document.",
    "Extract key points": "What are the key findings?",
    "Explain concepts": "Explain the important concepts.",
    "Study questions": "Write study questions with short, source-backed answers.",
    "Generate FAQs": "Generate frequently asked questions with answers.",
    "Extract conclusions": "What conclusions does this document provide?",
}


def respond(ws, cfg, question: str, whole: bool = False):
    try:
        with st.spinner("Reading your document…" if whole else "Finding supporting passages…"):
            model = chat_model(cfg)
            if whole:
                progress = st.empty()
                answer = analyze_document(question, ws.chunks, model, progress.caption)
                progress.empty()
            else:
                answer = answer_question(question, ws.index, ws.history, model, cfg.verify_relevance)
        ws.append(Turn(question, answer))
        if whole:
            st.session_state.next_view = "Chat"
        st.rerun()
    except Exception as error:
        st.error(friendly_error(error))


def chat(ws, cfg):
    for i, turn in enumerate(ws.history):
        with st.chat_message("user"):
            st.text(turn.question)
        with st.chat_message("assistant", avatar=":material/auto_stories:"):
            st.markdown(turn.answer.text)
            st.caption(turn.time.strftime("%d %b · %H:%M %Z"))
            with st.expander("Copy response"):
                st.code(turn.answer.text, language="markdown", wrap_lines=True)
            if turn.answer.sources:
                with st.expander(f"Supporting evidence ({len(turn.answer.sources)})"):
                    source_panel(turn.answer.sources, f"chat_{i}", ws)
    if not ws.history:
        st.subheader("Ask your document")
        if ws.index:
            st.caption("Choose a starting question or write your own.")
            for label in (
                "Generate summary",
                "Extract key points",
                "Explain concepts",
                "Extract conclusions",
            ):
                if st.button(ACTIONS[label], key=f"suggest_{label}", icon=":material/north_east:"):
                    respond(ws, cfg, ACTIONS[label], whole=label == "Generate summary")
        else:
            st.info(
                "Your PDF is ready to preview. Verify the OpenAI connection and index the document to start chatting."
            )
    question = st.chat_input("Ask a question about this PDF…", disabled=not ws.index, max_chars=3000)
    if question:
        respond(ws, cfg, question)


def analysis_actions(ws, cfg):
    st.subheader("Document analysis")
    st.caption(
        "Each action reads every text chunk in bounded batches. Results are added to the conversation."
    )
    choice = st.selectbox("Analysis", list(ACTIONS))
    if st.button("Run analysis", type="primary", disabled=not ws.index):
        respond(ws, cfg, ACTIONS[choice], whole=True)
