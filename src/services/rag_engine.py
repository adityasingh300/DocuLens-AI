import json
import re
from dataclasses import dataclass

from langchain_core.documents import Document
from langchain_core.messages import HumanMessage, SystemMessage
from pydantic import BaseModel, Field

from src.prompts.templates import ANSWER_FORMAT, GUARD, REFUSAL, REWRITE, SYSTEM
from src.services.vector_store import DocumentIndex
from src.utils.validators import UserError, question_text


class Evidence(BaseModel):
    source_id: str
    quote: str


class Block(BaseModel):
    markdown: str = Field(max_length=2400)
    evidence: list[Evidence]


class Draft(BaseModel):
    blocks: list[Block]


@dataclass(frozen=True)
class Source:
    id: str
    doc: Document
    distance: float | None = None

    @property
    def page(self) -> int:
        return self.doc.metadata["page"]

    def context(self) -> dict:
        return {
            "source_id": self.id,
            "page": self.page,
            "chunk_id": self.doc.metadata["chunk_id"],
            "text": self.doc.page_content,
        }


@dataclass
class Answer:
    text: str
    sources: list[Source]


def messages(instruction: str, **fields) -> list:
    return [SystemMessage(content=instruction)] + [
        HumanMessage(content=json.dumps({key: value}, ensure_ascii=False)) for key, value in fields.items()
    ]


def matches(evidence: Evidence, by_id: dict[str, Source]) -> bool:
    quote = " ".join(evidence.quote.split())
    return bool(
        quote
        and evidence.source_id in by_id
        and quote in " ".join(by_id[evidence.source_id].doc.page_content.split())
    )


def validate(block: Block, by_id: dict[str, Source]) -> str:
    # Only the application may render source markers or model-generated links.
    if (
        not block.markdown.strip()
        or not block.evidence
        or not all(matches(item, by_id) for item in block.evidence)
        or re.search(
            r"\[(?:[^\]]*)\]|\b(?:pages?|pp?\.)\s*#?\s*\d|https?://|<\s*/?[a-zA-Z]", block.markdown, re.I
        )
    ):
        raise UserError(
            "The answer contained an unverifiable citation or reference. Try rephrasing the question."
        )
    pages = dict.fromkeys(by_id[item.source_id].page for item in block.evidence)
    return block.markdown.strip() + " " + " ".join(f"[Page {page}]" for page in pages)


def draft_blocks(model, question: str, sources: list[Source]) -> list[Block]:
    draft = model.with_structured_output(Draft, method="function_calling").invoke(
        messages(
            SYSTEM + "\n" + ANSWER_FORMAT,
            question=question,
            document_context=[s.context() for s in sources],
        )
    )
    if not isinstance(draft, Draft):
        raise UserError("The model returned an unreadable answer. Please retry.")
    by_id = {s.id: s for s in sources}
    for block in draft.blocks:
        validate(block, by_id)
    return draft.blocks


def answer_question(
    question: str, index: DocumentIndex | None, history: list, model, verify: bool = True
) -> Answer:
    query = question_text(question)
    if index is None:
        raise UserError("Index a PDF before asking a question.")
    if history:
        recent = [
            {"question": turn.question[:1000], "reply": turn.answer.text[:1200]} for turn in history[-3:]
        ]
        rewrite = model.invoke(messages(REWRITE, recent_conversation=recent, latest_question=query)).content
        if isinstance(rewrite, str) and rewrite.strip():
            query = question_text(rewrite)
    sources = [Source(f"S{i}", doc, distance) for i, (doc, distance) in enumerate(index.retrieve(query), 1)]
    by_id = {s.id: s for s in sources}
    if not sources:
        return Answer(REFUSAL, [])
    if verify:
        guard = model.with_structured_output(Evidence, method="function_calling").invoke(
            messages(GUARD, question=query, document_context=[s.context() for s in sources])
        )
        if not isinstance(guard, Evidence) or not matches(guard, by_id):
            return Answer(REFUSAL, sources)
    blocks = draft_blocks(model, query, sources)
    return Answer("\n\n".join(validate(b, by_id) for b in blocks) or REFUSAL, sources)
