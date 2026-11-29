"""Local phrase search and document-scoped reading notes."""

import hashlib
import re
from dataclasses import dataclass

from langchain_core.documents import Document


@dataclass(frozen=True)
class PageMatch:
    page: int
    count: int
    before: str
    match: str
    after: str

    @property
    def excerpt(self) -> str:
        return self.before + self.match + self.after


def find_pages(pages: list[Document], phrase: str) -> list[PageMatch]:
    """Count literal matches per physical page, preserving original text in the excerpt."""
    words = phrase.split()
    if not words:
        return []
    pattern = re.compile(r"\s+".join(re.escape(word) for word in words), re.IGNORECASE)
    results = []
    for doc in pages:
        content = doc.page_content
        matches = pattern.finditer(content)
        first = next(matches, None)
        if first:
            left, right = first.span()
            before = content[max(0, left - 110) : left]
            after = content[right : right + 200]
            if left > 110:
                before = re.sub(r"^\S*\s+", "", before, count=1)
            if right + len(after) < len(content):
                endings = list(re.finditer(r"[.!?](?=\s)|\n", after))
                after = after[: endings[-1].end()].rstrip() if endings else re.sub(r"\s+\S*$", "", after)
            results.append(
                PageMatch(
                    doc.metadata["page"],
                    1 + sum(1 for _ in matches),
                    before,
                    first.group(),
                    after,
                )
            )
    return results


@dataclass
class Clipping:
    page: int
    passage: str
    note: str = ""


def clipping_id(page: int, passage: str) -> str:
    return hashlib.sha256(f"{page}\0{passage}".encode()).hexdigest()


def _literal(text: str) -> str:
    """Markdown indented blocks keep PDF text, HTML and notes literal in exports."""
    return "\n".join("    " + line for line in text.splitlines())


def export_notebook(filename: str, clippings: list[Clipping]) -> str:
    sections = ["# Reading notebook", "Document\n\n" + _literal(filename)]
    for clip in clippings:
        sections.append(f"## Page {clip.page}\n\n" + _literal(clip.passage))
        if clip.note.strip():
            sections.append("Reader note\n\n" + _literal(clip.note.strip()))
    return "\n\n".join(sections) + "\n"
