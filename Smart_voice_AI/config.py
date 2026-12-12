import os
from pathlib import Path

# ====== CHANGE THIS: write your MySQL password between the quotes ======
MYSQL_PASSWORD = "Prachi@12345"
# =======================================================================

BASE_DIR = Path(__file__).parent
MODEL_PATH = BASE_DIR / "models" / "invoice_classifier.joblib"
DATASET_PATH = BASE_DIR / "dataset" / "invoices.csv"

DB = {
    "host": os.getenv("DB_HOST", "localhost"),
    "user": os.getenv("DB_USER", "root"),
    "password": os.getenv("DB_PASSWORD", MYSQL_PASSWORD),
    "charset": "utf8mb4",
}
DB_NAME = os.getenv("DB_NAME", "smartinvoice")

TESSERACT_CMD = os.getenv("TESSERACT_CMD", r"C:\Program Files\Tesseract-OCR\tesseract.exe")
CONFIDENCE_THRESHOLD = 0.6
