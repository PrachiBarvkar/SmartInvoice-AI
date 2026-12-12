import hashlib
import hmac
import os

import pandas as pd
import pymysql

from config import DB, DB_NAME

COLUMNS = ["id", "file_name", "vendor", "invoice_no", "date", "amount", "tax",
           "category", "confidence", "raw_text", "created_at"]


def _run(sql: str, args: tuple = (), fetch: bool = False, use_db: bool = True):
    with pymysql.connect(**DB, database=DB_NAME if use_db else None,
                         cursorclass=pymysql.cursors.DictCursor, autocommit=True) as con:
        with con.cursor() as cur:
            cur.execute(sql, args)
            return cur.fetchall() if fetch else cur.lastrowid


def init_db() -> None:
    _run(f"CREATE DATABASE IF NOT EXISTS `{DB_NAME}` CHARACTER SET utf8mb4", use_db=False)
    _run("""CREATE TABLE IF NOT EXISTS users (
        id INT AUTO_INCREMENT PRIMARY KEY,
        name VARCHAR(100) NOT NULL,
        email VARCHAR(150) NOT NULL UNIQUE,
        password_hash VARCHAR(255) NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)""")
    _run("""CREATE TABLE IF NOT EXISTS invoices (
        id INT AUTO_INCREMENT PRIMARY KEY,
        user_id INT NOT NULL,
        file_name VARCHAR(255),
        vendor VARCHAR(150),
        invoice_no VARCHAR(80),
        invoice_date DATE,
        amount DECIMAL(12,2) DEFAULT 0,
        tax DECIMAL(12,2) DEFAULT 0,
        category VARCHAR(60),
        confidence FLOAT,
        raw_text MEDIUMTEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE)""")


# ---------- authentication ----------
def _hash(password: str, salt: bytes | None = None) -> str:
    salt = salt or os.urandom(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 200_000)
    return f"{salt.hex()}${digest.hex()}"


def create_user(name: str, email: str, password: str) -> bool:
    try:
        _run("INSERT INTO users (name, email, password_hash) VALUES (%s, %s, %s)",
             (name.strip(), email.lower().strip(), _hash(password)))
        return True
    except pymysql.err.IntegrityError:
        return False


def verify_user(email: str, password: str) -> dict | None:
    rows = _run("SELECT id, name, email, password_hash FROM users WHERE email = %s",
                (email.lower().strip(),), fetch=True)
    if not rows:
        return None
    stored = rows[0]["password_hash"]
    if hmac.compare_digest(_hash(password, bytes.fromhex(stored.split("$")[0])), stored):
        return {k: rows[0][k] for k in ("id", "name", "email")}
    return None


# ---------- invoices ----------
def add_invoice(user_id: int, file_name: str, vendor: str, invoice_no: str, invoice_date,
                amount: float, tax: float, category: str, confidence: float, raw_text: str) -> None:
    _run("""INSERT INTO invoices (user_id, file_name, vendor, invoice_no, invoice_date, amount, tax,
            category, confidence, raw_text) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)""",
         (user_id, file_name, vendor, invoice_no, invoice_date, amount, tax, category, confidence, raw_text))


def get_invoices(user_id: int) -> pd.DataFrame:
    rows = _run("""SELECT id, file_name, vendor, invoice_no,
                   COALESCE(invoice_date, DATE(created_at)) AS date,
                   amount, tax, category, confidence, raw_text, created_at
                   FROM invoices WHERE user_id = %s ORDER BY date DESC, id DESC""", (user_id,), fetch=True)
    df = pd.DataFrame(rows, columns=COLUMNS)
    df[["amount", "tax"]] = df[["amount", "tax"]].astype(float)
    return df


def delete_invoice(user_id: int, invoice_id: int) -> None:
    _run("DELETE FROM invoices WHERE id = %s AND user_id = %s", (invoice_id, user_id))
