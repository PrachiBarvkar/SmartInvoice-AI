import os

import cv2
import fitz  # PyMuPDF
import numpy as np
import pytesseract

from config import TESSERACT_CMD

if os.path.exists(TESSERACT_CMD):
    pytesseract.pytesseract.tesseract_cmd = TESSERACT_CMD


def _ocr(image: np.ndarray) -> str:
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    binary = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)[1]
    return pytesseract.image_to_string(binary)


def extract_text(data: bytes, filename: str) -> str:
    """Read text from a PDF (embedded text first, OCR fallback) or an image."""
    if filename.lower().endswith(".pdf"):
        doc = fitz.open(stream=data, filetype="pdf")
        text = "\n".join(page.get_text() for page in doc)
        if len(text.strip()) > 30:
            return text
        pages = (np.frombuffer(p.get_pixmap(dpi=200).tobytes("png"), np.uint8) for p in doc)
        return "\n".join(_ocr(cv2.imdecode(buf, cv2.IMREAD_COLOR)) for buf in pages)
    image = cv2.imdecode(np.frombuffer(data, np.uint8), cv2.IMREAD_COLOR)
    return _ocr(image)
