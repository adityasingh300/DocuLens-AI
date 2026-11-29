from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from openai import OpenAI

from config.settings import Settings
from src.utils.validators import UserError


def check_connection(settings: Settings) -> None:
    if not settings.api_key:
        raise UserError("Set OPENAI_API_KEY in .env and restart the app.")
    with OpenAI(api_key=settings.api_key, timeout=settings.timeout, max_retries=1) as client:
        for model in {settings.embedding, settings.model}:
            client.models.retrieve(model)


def embeddings(settings: Settings) -> OpenAIEmbeddings:
    return OpenAIEmbeddings(
        api_key=settings.api_key,
        model=settings.embedding,
        chunk_size=64,
        request_timeout=settings.timeout,
        max_retries=2,
        check_embedding_ctx_length=False,
    )


def chat_model(settings: Settings) -> ChatOpenAI:
    options = {"temperature": 0} if settings.model.startswith(("gpt-4o", "gpt-4.1")) else {}
    return ChatOpenAI(
        api_key=settings.api_key,
        model=settings.model,
        timeout=settings.timeout,
        max_retries=2,
        max_completion_tokens=3200,
        **options,
    )
