"""Rule-based invoice assistant. Totals and records come straight from SQL data (no LLM guessing)."""
import re

import pandas as pd

COLS = ["vendor", "invoice_no", "date", "amount", "category"]
ALIASES = {"electricity": "Utilities", "water": "Utilities", "gas": "Utilities",
           "internet": "Internet & Telecom", "broadband": "Internet & Telecom", "mobile": "Internet & Telecom",
           "flight": "Travel", "cab": "Travel", "medicine": "Medical", "hospital": "Medical",
           "stationery": "Office Supplies", "office": "Office Supplies"}
HELP = ("Try: total electricity bill, invoices above 10000, which vendor has the highest bill, "
        "monthly expenses, summarize latest invoice.")


def _money(x: float) -> str:
    return f"₹{x:,.2f}"


def answer(df: pd.DataFrame, question: str) -> tuple[str, pd.DataFrame | None]:
    if df.empty:
        return "No invoices yet. Upload one first.", None
    q = question.lower()

    m = re.search(r"(?:above|over|more than|greater than)\s*(?:₹|rs\.?)?\s*([\d,]+)", q)
    if m:
        limit = float(m.group(1).replace(",", ""))
        result = df[df.amount > limit]
        return f"{len(result)} invoice(s) above {_money(limit)}.", result[COLS]

    keys = {c.lower(): c for c in df.category.unique()}
    keys.update({k: v for k, v in ALIASES.items() if v in set(df.category)})
    for key, category in keys.items():
        if key in q:
            subset = df[df.category == category]
            return f"{category}: {_money(subset.amount.sum())} across {len(subset)} invoice(s).", subset[COLS]

    if "vendor" in q and any(w in q for w in ("highest", "top", "most")):
        top = df.groupby("vendor").amount.sum().nlargest(1)
        return f"{top.index[0]} has the highest billing: {_money(top.iloc[0])}.", None
    if "month" in q:
        monthly = df.groupby(pd.to_datetime(df.date).dt.strftime("%Y-%m")).amount.sum().reset_index()
        monthly.columns = ["Month", "Amount"]
        return "Monthly spending:", monthly
    if any(w in q for w in ("summar", "latest", "last")):
        r = df.sort_values("created_at").iloc[-1]
        return (f"Latest invoice: {r.vendor} ({r.category}), {_money(r.amount)} on {r.date}, "
                f"invoice no {r.invoice_no or 'n/a'}."), None
    if "how many" in q or "count" in q:
        return f"You have {len(df)} invoices.", None
    if "total" in q or "spend" in q:
        return f"Total spending is {_money(df.amount.sum())} across {len(df)} invoices.", None
    return HELP, None
