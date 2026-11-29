import re
import unicodedata
from pathlib import PureWindowsPath


class UserError(ValueError):
    """An error whose message can safely be shown to a user."""


def validate_upload(data: bytes, name: str, max_mb: int) -> str:
    name = PureWindowsPath(name).name
    name = re.sub(r"[^\w. ()-]", "_", unicodedata.normalize("NFC", name))[-160:]
    if not name.lower().endswith(".pdf"):
        raise UserError("Choose a file with a .pdf extension.")
    if len(data) > max_mb * 1024**2:
        raise UserError(f"This file exceeds the {max_mb} MB upload limit.")
    if not data:
        raise UserError("The uploaded file is empty.")
    if not data.startswith(b"%PDF-"):
        raise UserError("The file does not have a valid PDF header.")
    return name


def question_text(value: str) -> str:
    value = value.strip()
    if not value or len(value) > 3000:
        raise UserError("Enter a question between 1 and 3,000 characters.")
    return value
