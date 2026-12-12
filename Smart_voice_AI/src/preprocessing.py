import re


def clean_text(text: str) -> str:
    """Lowercase, keep letters only, collapse whitespace (numbers do not help classification)."""
    text = re.sub(r"[^a-z\s]", " ", text.lower())
    return re.sub(r"\s+", " ", text).strip()
