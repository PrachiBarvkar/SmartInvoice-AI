from functools import lru_cache

import joblib

from config import MODEL_PATH
from src.preprocessing import clean_text


@lru_cache(maxsize=1)
def _model():
    if not MODEL_PATH.exists():
        raise FileNotFoundError("Model not found. Run: python train_model.py")
    return joblib.load(MODEL_PATH)


def categories() -> list[str]:
    return list(_model().classes_)


def classify(text: str) -> tuple[str, float]:
    """Return (predicted category, confidence)."""
    model = _model()
    proba = model.predict_proba([clean_text(text)])[0]
    best = proba.argmax()
    return model.classes_[best], float(proba[best])
