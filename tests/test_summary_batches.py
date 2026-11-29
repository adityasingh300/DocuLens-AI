import json
from types import SimpleNamespace

from langchain_core.documents import Document

from src.services.rag_engine import Block, Draft, Evidence
from src.services.summarizer import Selection, analyze_document


def test_every_chunk_is_read_and_reduction_retains_real_pages():
    chunks = [
        Document(page_content=f"Observed item {i}.", metadata={"chunk_id": str(i), "page": i + 1})
        for i in range(72)
    ]
    seen = []
    reductions = []

    class Model:
        def with_structured_output(self, schema, **kwargs):
            def invoke(inputs):
                if schema is Selection:
                    notes = json.loads(inputs[-1].content)["notes"]
                    reductions.append(len(notes))
                    return Selection(indices=[0, len(notes) - 1])
                group = json.loads(inputs[-1].content)["document_context"]
                seen.extend(s["chunk_id"] for s in group)
                assert len(group) <= 6
                return Draft(
                    blocks=[
                        Block(
                            markdown=s["text"],
                            evidence=[Evidence(source_id=s["source_id"], quote=s["text"])],
                        )
                        for s in (group[0], group[-1])
                    ]
                )

            return SimpleNamespace(invoke=invoke)

    result = analyze_document("Summarize", chunks, Model(), lambda _: None)
    assert seen == [str(i) for i in range(72)]
    assert reductions and max(reductions) <= 12
    assert "[Page 1]" in result.text and "[Page 72]" in result.text
    assert len(result.sources) <= 8
