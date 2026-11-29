import logging
import os

from openai import APIConnectionError, APIStatusError, APITimeoutError, AuthenticationError, RateLimitError

from src.utils.validators import UserError

log = logging.getLogger("doculens")


def configure_logging() -> None:
    log.setLevel(getattr(logging, os.getenv("LOG_LEVEL", "INFO").upper(), logging.INFO))
    for name in ("httpx", "httpcore", "openai", "pypdf", "chromadb"):
        logging.getLogger(name).setLevel(logging.ERROR)


def friendly_error(error: Exception) -> str:
    log.warning("Operation failed (%s)", type(error).__name__)
    if isinstance(error, UserError):
        return str(error)
    if isinstance(error, AuthenticationError):
        return "OpenAI rejected the API key. Update .env and restart the app."
    if isinstance(error, RateLimitError):
        return "OpenAI reached a rate or quota limit. Check your balance or retry shortly."
    if isinstance(error, APITimeoutError):
        return "OpenAI timed out. Please retry."
    if isinstance(error, APIConnectionError):
        return "Unable to reach OpenAI. Check your network and retry."
    if isinstance(error, APIStatusError):
        return "OpenAI could not complete this request. Check model access and API configuration."
    return "This operation could not finish. Please retry or choose a different PDF."
