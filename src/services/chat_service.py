from dataclasses import dataclass, field
from datetime import datetime

from src.services.rag_engine import Answer


@dataclass
class Turn:
    question: str
    answer: Answer
    time: datetime = field(default_factory=lambda: datetime.now().astimezone())


def export_chat(name: str, history: list[Turn]) -> str:
    sections = [f"# DocuLens AI · {name}"]
    for turn in history:
        sections.append(
            f"## {turn.question}\n\n{turn.time.isoformat(timespec='minutes')}\n\n{turn.answer.text}"
        )
        sections.extend(
            f"- {s.id} · {s.doc.metadata['filename']} · Page {s.page}: {s.doc.page_content}"
            for s in turn.answer.sources
        )
    return "\n\n".join(sections)
