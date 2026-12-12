import datetime as dt

import pandas as pd
import streamlit as st

from config import CONFIDENCE_THRESHOLD
from src import database as db
from src.classification import categories, classify
from src.extraction import extract_fields
from src.ocr import extract_text
from src.ui import hero

hero("Upload Invoice", "Upload one invoice to review it, or hundreds at once")
user_id = st.session_state.user["id"]
TYPES = ["pdf", "png", "jpg", "jpeg"]
bulk_tab, single_tab = st.tabs(["📦 Bulk upload (many files)", "🔍 Review one invoice"])

with bulk_tab:
    files = st.file_uploader("Select many invoices at once (PDF, JPG, PNG)", type=TYPES,
                             accept_multiple_files=True, key="bulk")
    if files and st.button(f"Process and save {len(files)} invoice(s)", type="primary"):
        existing_df = db.get_invoices(user_id)
        existing = set(zip(existing_df.vendor, existing_df.invoice_no))
        bar = st.progress(0.0, text="Starting...")
        results = []
        for i, f in enumerate(files, 1):
            try:
                text = extract_text(f.getvalue(), f.name)
                if not text.strip():
                    raise ValueError("no readable text")
                category, confidence = classify(text)
                fields = extract_fields(text)
                if (fields["vendor"], fields["invoice_no"]) in existing:
                    status = "⏭️ skipped (already saved)"
                else:
                    db.add_invoice(user_id, f.name, fields["vendor"], fields["invoice_no"],
                                   fields["date"] or dt.date.today(), fields["amount"], fields["tax"],
                                   category, confidence, text)
                    existing.add((fields["vendor"], fields["invoice_no"]))
                    status = "✅ saved"
                results.append({"file": f.name, "vendor": fields["vendor"], "category": category,
                                "amount": fields["amount"], "confidence": f"{confidence:.0%}", "status": status})
            except Exception as exc:
                results.append({"file": f.name, "vendor": "", "category": "", "amount": 0.0,
                                "confidence": "", "status": f"❌ {exc}"})
            bar.progress(i / len(files), text=f"Processed {i} of {len(files)}")
        saved = sum(r["status"] == "✅ saved" for r in results)
        st.success(f"Done. {saved} new invoice(s) saved out of {len(files)}. Open the Dashboard to see them.")
        st.dataframe(pd.DataFrame(results), use_container_width=True, hide_index=True)

with single_tab:
    file = st.file_uploader("PDF, JPG or PNG", type=TYPES, key="single")
    if file and st.button("Process with AI", type="primary"):
        with st.spinner("Reading invoice, extracting data and predicting category..."):
            text = extract_text(file.getvalue(), file.name)
            if not text.strip():
                st.error("No readable text found in this file.")
                st.stop()
            category, confidence = classify(text)
            st.session_state.draft = {"file": file.name, "text": text, "category": category,
                                      "confidence": confidence, **extract_fields(text)}

    draft = st.session_state.get("draft")
    if draft:
        if draft["confidence"] < CONFIDENCE_THRESHOLD:
            st.warning(f"Low confidence ({draft['confidence']:.0%}). Please check the category and fields.")
        else:
            st.success(f"Predicted category: **{draft['category']}** ({draft['confidence']:.0%} confidence)")
        with st.form("review"):
            c1, c2 = st.columns(2)
            vendor = c1.text_input("Vendor", draft["vendor"])
            number = c2.text_input("Invoice number", draft["invoice_no"])
            date = c1.date_input("Invoice date", draft["date"] or dt.date.today())
            options = categories()
            category = c2.selectbox("Category", options, index=options.index(draft["category"]))
            amount = c1.number_input("Amount (₹)", min_value=0.0, value=float(draft["amount"]), step=1.0)
            tax = c2.number_input("Tax (₹)", min_value=0.0, value=float(draft["tax"]), step=1.0)
            if st.form_submit_button("Save invoice", type="primary"):
                db.add_invoice(user_id, draft["file"], vendor, number, date, amount, tax,
                               category, draft["confidence"], draft["text"])
                st.session_state.pop("draft")
                st.success("Invoice saved.")
        with st.expander("Extracted text"):
            st.text(draft["text"])