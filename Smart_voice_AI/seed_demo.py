import random
from datetime import date, timedelta

from src import database as db
from src.make_dataset import DATA

email = input("Your registered email: ").strip().lower()
rows = db._run("SELECT id FROM users WHERE email=%s", (email,), fetch=True)
if not rows:
    raise SystemExit("Email not found. Register in the app first.")
user_id = rows[0]["id"]

rng = random.Random(1)
for _ in range(40):
    category = rng.choice(list(DATA))
    vendors, words = DATA[category]
    vendor = rng.choice(vendors)
    amount = round(rng.uniform(150, 25000), 2)
    day = date(2026, 1, 1) + timedelta(days=rng.randint(0, 340))
    number = f"INV-{rng.randint(1000, 9999)}"
    text = f"{vendor}\nInvoice No: {number}\n" + "\n".join(rng.sample(words, 4)) + f"\nTotal Amount: {amount}"
    db.add_invoice(user_id, "demo.pdf", vendor, number, day, amount,
                   round(amount * 0.18 / 1.18, 2), category, 0.95, text)
print("Added 40 demo invoices.")
