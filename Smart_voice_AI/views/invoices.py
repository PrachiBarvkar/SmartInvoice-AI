import streamlit as st

from src import database as db
from src.ui import hero

user_id = st.session_state.user["id"]
hero("All Invoices", "Search, filter, download and manage every invoice")
df = db.get_invoices(user_id)
if df.empty:
    st.info("No invoices yet.")
    st.stop()

c1, c2 = st.columns([2, 1])
query = c1.text_input("Search", placeholder="Vendor or invoice number")
chosen = c2.multiselect("Category", sorted(df.category.unique()))
if query:
    df = df[df.vendor.str.contains(query, case=False, na=False)
            | df.invoice_no.str.contains(query, case=False, na=False)]
if chosen:
    df = df[df.category.isin(chosen)]

table = df.drop(columns=["raw_text", "created_at"])
st.dataframe(table, use_container_width=True, hide_index=True)
st.download_button("Download CSV", table.to_csv(index=False), "invoices.csv", "text/csv")

if not df.empty:
    st.subheader("Invoice details")
    labels = {r.id: f"#{r.id} · {r.vendor} · ₹{r.amount:,.0f}" for r in df.itertuples()}
    selected = st.selectbox("Select invoice", list(labels), format_func=labels.get)
    row = df[df.id == selected].iloc[0]
    a, b, c = st.columns(3)
    a.metric("Amount", f"₹{row.amount:,.2f}")
    b.metric("Tax", f"₹{row.tax:,.2f}")
    c.metric("Category", row.category)
    st.caption(f"File: {row.file_name} · Date: {row.date} · Confidence: {row.confidence:.0%}")
    with st.expander("Extracted text"):
        st.text(row.raw_text)
    if st.button("Delete invoice"):
        db.delete_invoice(user_id, int(selected))
        st.rerun()