"""Synthetic labelled invoice texts so the project runs end-to-end.
Replace dataset/invoices.csv with real OCR text + labels for better accuracy."""
import random

import pandas as pd

DATA = {
    "Utilities": (["State Electricity Board", "City Power Distribution", "Municipal Water Supply", "Mahanagar Gas"],
                  ["electricity bill", "units consumed", "meter reading", "energy charges", "fixed charges",
                   "water charges", "gas supply", "billing period", "due date", "connection no"]),
    "Internet & Telecom": (["Airtel Broadband", "Jio Fiber", "BSNL", "Vodafone Idea", "ACT Fibernet"],
                           ["broadband plan", "data usage", "postpaid mobile", "recharge", "unlimited data",
                            "router rental", "mbps", "plan validity", "monthly plan", "static ip"]),
    "Travel": (["IndiGo Airlines", "IRCTC", "MakeMyTrip", "Ola Cabs", "Uber India"],
               ["flight ticket", "pnr", "boarding", "passenger", "fare", "train ticket", "cab ride",
                "hotel booking", "airport", "journey date"]),
    "Food": (["Hotel Sagar", "Zomato", "Swiggy", "Cafe Coffee Day", "Dominos Pizza"],
             ["food order", "restaurant", "dine in", "paneer", "biryani", "service charge", "delivery fee",
              "table no", "beverages", "thali"]),
    "Medical": (["Apollo Pharmacy", "City Hospital", "MedPlus", "Lal Path Labs", "Sunrise Clinic"],
                ["patient name", "consultation fee", "medicines", "tablet", "diagnostic test", "doctor",
                 "prescription", "lab report", "admission", "pharmacy"]),
    "Office Supplies": (["Staples India", "Amazon Business", "Office Depot", "Stationery Mart"],
                        ["printer cartridge", "a4 paper", "stationery", "pen", "notebook", "stapler", "toner",
                         "file folders", "office chair", "quantity"]),
    "Rent": (["Sai Realty", "Prestige Properties", "Owner Rent Receipt", "Green Park Housing"],
             ["monthly rent", "landlord", "tenant", "property address", "security deposit",
              "maintenance charges", "lease", "flat no", "rent for month", "rental agreement"]),
}


def build(path, per_class: int = 150, seed: int = 42) -> None:
    rng = random.Random(seed)
    rows = []
    for category, (vendors, words) in DATA.items():
        for _ in range(per_class):
            text = (f"{rng.choice(vendors)}\nInvoice No: INV-{rng.randint(1000, 9999)}\n"
                    f"Date: {rng.randint(1, 28):02d}-{rng.randint(1, 12):02d}-2026\n"
                    + "\n".join(rng.sample(words, rng.randint(3, 6)))
                    + f"\nTotal Amount: {rng.randint(150, 25000)}")
            rows.append((text, category))
    path.parent.mkdir(exist_ok=True)
    pd.DataFrame(rows, columns=["text", "category"]).sample(frac=1, random_state=seed).to_csv(path, index=False)
