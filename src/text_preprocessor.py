import re


def preprocess_text(text: str | None) -> str:
    """Normalize text consistently for training and prediction."""
    if not text:
        return ""

    normalized = text.lower()
    normalized = re.sub(r"[^a-z0-9\s]", " ", normalized)
    normalized = re.sub(r"\s+", " ", normalized)
    return normalized.strip()
