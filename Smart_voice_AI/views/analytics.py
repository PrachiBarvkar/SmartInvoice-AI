import pandas as pd
import plotly.express as px
import streamlit as st

from src import database as db
from src.ui import PALETTE, hero, style

hero("Analytics", "Where your money goes, by category, vendor and month")
df = db.get_invoices(st.session_state.user["id"])
if df.empty:
    st.info("No data yet.")
    st.stop()

df["month"] = pd.to_datetime(df.date).dt.strftime("%Y-%m")
c1, c2 = st.columns(2)
c1.plotly_chart(style(px.bar(df.groupby("category", as_index=False).amount.sum(), x="category", y="amount",
                             color="category", title="Spending by category", color_discrete_sequence=PALETTE)),
                use_container_width=True)
vendors = df.groupby("vendor", as_index=False).amount.sum().nlargest(10, "amount")
c2.plotly_chart(style(px.bar(vendors, x="amount", y="vendor", orientation="h", title="Top 10 vendors",
                             color="amount", color_continuous_scale=["#4DA3FF", "#6C63FF"])),
                use_container_width=True)
monthly = df.groupby(["month", "category"], as_index=False).amount.sum().sort_values("month")
st.plotly_chart(style(px.bar(monthly, x="month", y="amount", color="category",
                             title="Monthly spending by category", color_discrete_sequence=PALETTE), 420),
                use_container_width=True)