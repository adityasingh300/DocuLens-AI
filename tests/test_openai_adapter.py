"""Run both production LangChain adapters against OpenAI-shaped HTTP responses."""

import json

import httpx

from config.settings import Settings
from src.services import embedding_service
from src.services.rag_engine import answer_question
from src.utils.session_manager import Workspace


def test_openai_protocol_to_chroma_and_back(sample, monkeypatch):
    calls = []
    quote = "Staff counted 184 visits across 12 pilot evenings."

    def handle(request):
        body = json.loads(request.content)
        path = request.url.path
        calls.append(path)
        if path.endswith("/embeddings"):
            values = body["input"]
            assert body["model"] == "text-embedding-3-small"
            result = {
                "object": "list",
                "model": body["model"],
                "data": [
                    {
                        "object": "embedding",
                        "index": i,
                        "embedding": [float(t.lower().count("visits")), 1.0],
                    }
                    for i, t in enumerate(values)
                ],
                "usage": {"prompt_tokens": 1, "total_tokens": 1},
            }
        else:
            assert path.endswith("/chat/completions")
            schema = body["tools"][0]["function"]["name"]
            context = json.loads(body["messages"][-1]["content"])["document_context"]
            proof = {
                "source_id": next(s["source_id"] for s in context if quote in s["text"]),
                "quote": quote,
            }
            arguments = (
                proof
                if schema == "Evidence"
                else {"blocks": [{"markdown": "184 visits.", "evidence": [proof]}]}
            )
            result = {
                "id": "test",
                "object": "chat.completion",
                "model": body["model"],
                "created": 1,
                "choices": [
                    {
                        "index": 0,
                        "finish_reason": "tool_calls",
                        "message": {
                            "role": "assistant",
                            "content": None,
                            "tool_calls": [
                                {
                                    "id": "call1",
                                    "type": "function",
                                    "function": {"name": schema, "arguments": json.dumps(arguments)},
                                }
                            ],
                        },
                    }
                ],
            }
        return httpx.Response(200, json=result)

    cfg = Settings(api_key="offline-test")
    with httpx.Client(transport=httpx.MockTransport(handle)) as client:
        for name in ("OpenAIEmbeddings", "ChatOpenAI"):
            original = getattr(embedding_service, name)
            monkeypatch.setattr(
                embedding_service,
                name,
                lambda original=original, **kwargs: original(http_client=client, **kwargs),
            )
        ws = Workspace()
        try:
            ws.open(sample, "sample.pdf", 20, lambda _: None)
            ws.build_index(embedding_service.embeddings(cfg), lambda _: None)
            result = answer_question("How many visits?", ws.index, [], embedding_service.chat_model(cfg))
            assert result.text == "184 visits. [Page 2]"
            assert calls == ["/v1/embeddings"] * 2 + ["/v1/chat/completions"] * 2
        finally:
            ws.remove()
