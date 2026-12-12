import random
from datetime import date, timedelta
from pathlib import Path

import fitz

from src.make_dataset import DATA

OUT = Path("sample_invoices")
OUT.mkdir(exist_ok=True)
rng = random.Random(7)
ADDRESSES = ["Katraj, Pune 411046", "FC Road, Pune 411004", "College Road, Nashik 422005",
             "Andheri East, Mumbai 400069", "Station Road, Ahilyanagar 414001"]
CATEGORIES = list(DATA)

for i in range(100):
    category = CATEGORIES[i % len(CATEGORIES)]
    vendors, words = DATA[category]
    vendor = rng.choice(vendors)
    day = date(2026, 1, 1) + timedelta(days=rng.randint(0, 340))
    items = rng.sample(words, rng.randint(3, 5))
    prices = [rng.randint(100, 4000) for _ in items]
    subtotal = sum(prices)
    gst = round(subtotal * 0.18, 2)

    doc = fitz.open()
    page = doc.new_page()
    page.insert_text((50, 70), vendor, fontsize=20, fontname="hebo")
    page.insert_text((50, 92), rng.choice(ADDRESSES), fontsize=10, fontname="helv")
    lines = [f"Invoice No: INV-{2000 + i}", f"Date: {day:%d-%m-%Y}", "", "Description / Amount (Rs.)", ""]
    lines += [f"{w.title():<34}{p:>9.2f}" for w, p in zip(items, prices)]
    lines += ["", f"Subtotal: {subtotal:.2f}", f"GST Amount: {gst:.2f}", f"Total Amount: {subtotal + gst:.2f}",
              "", "Thank you for your business."]
    y = 140
    for line in lines:
        page.insert_text((50, y), line, fontsize=11, fontname="cour")
        y += 20
    slug = f"{i + 1:03d}_{category.replace(' & ', '_').replace(' ', '_')}_{vendor.replace(' ', '_')}"
    doc.save(OUT / f"{slug}.pdf")
    doc.close()
print(f"Created 100 invoices in {OUT.resolve()}")
