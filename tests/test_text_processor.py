from langchain_core.documents import Document

from src.services.text_processor import split_pages


def test_exact_fallback_overlap_and_metadata():
    text = "".join(chr(0x4E00 + i) for i in range(2000))
    docs = split_pages(
        [Document(page_content=text, metadata={"document_id": "abc", "filename": "a.pdf", "page": 7})]
    )
    assert [len(d.page_content) for d in docs] == [1000, 1000, 400]
    assert docs[0].page_content[-200:] == docs[1].page_content[:200]
    assert all(d.metadata["page"] == 7 and d.metadata["char_count"] == len(d.page_content) for d in docs)
    assert len({d.metadata["chunk_id"] for d in docs}) == 3
    assert split_pages([Document(page_content="  ")]) == []
