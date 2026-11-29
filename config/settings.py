import os
from dataclasses import dataclass, field

from dotenv import load_dotenv

CHUNK_SIZE = 1000
CHUNK_OVERLAP = 200
TOP_K = 3


@dataclass(frozen=True)
class Settings:
    api_key: str = field(default="", repr=False)
    model: str = "gpt-4o-mini"
    embedding: str = "text-embedding-3-small"
    max_mb: int = 20
    timeout: float = 45
    verify_relevance: bool = True

    @classmethod
    def load(cls):
        load_dotenv()
        for key, expected in (
            ("CHUNK_SIZE", CHUNK_SIZE),
            ("CHUNK_OVERLAP", CHUNK_OVERLAP),
            ("TOP_K", TOP_K),
        ):
            if os.getenv(key, str(expected)) != str(expected):
                raise ValueError(f"{key} must equal {expected}.")
        size = int(os.getenv("MAX_FILE_SIZE_MB", "20"))
        timeout = float(os.getenv("OPENAI_TIMEOUT_SECONDS", "45"))
        if not 1 <= size <= 200 or not 1 <= timeout <= 300:
            raise ValueError("Use an upload limit of 1–200 MB and a timeout of 1–300 seconds.")
        guard = os.getenv("VERIFY_RELEVANCE", "true").lower()
        if guard not in {"true", "false"}:
            raise ValueError("VERIFY_RELEVANCE must be true or false.")
        return cls(
            os.getenv("OPENAI_API_KEY", "").strip(),
            os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
            os.getenv("OPENAI_EMBEDDING_MODEL", "text-embedding-3-small"),
            size,
            timeout,
            guard == "true",
        )
