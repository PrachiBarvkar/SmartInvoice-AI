import re

import pandas as pd

_NUM = r"([\d,]+(?:\.\d{1,2})?)"


def _to_float(value: str) -> float:
    return float(value.replace(",", ""))


def extract_fields(text: str) -> dict:
    lines = [l.strip() for l in text.splitlines() if l.strip()]
    number = re.search(r"(?:invoice|bill|receipt)\s*(?:no|number|#)\.?[\s:#-]*([A-Za-z0-9/-]+)", text, re.I)
    date_match = re.search(r"\d{1,2}[-/.]\d{1,2}[-/.]\d{2,4}", text)
    totals = re.findall(r"(?:grand\s*total|total\s*amount|amount\s*due|total)\D{0,15}?" + _NUM, text, re.I)
    taxes = re.findall(r"(?:gst|tax|vat)[^\d\n]{0,20}(?:\d+(?:\.\d+)?\s*%[^\d\n]{0,10})?" + _NUM, text, re.I)

    date = pd.to_datetime(date_match.group(), dayfirst=True, errors="coerce") if date_match else pd.NaT
    return {
        "vendor": lines[0][:100] if lines else "",
        "invoice_no": number.group(1) if number else "",
        "date": None if pd.isna(date) else date.date(),
        "amount": max(map(_to_float, totals)) if totals else 0.0,
        "tax": _to_float(taxes[-1]) if taxes else 0.0,
    }