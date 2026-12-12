import pandas as pd
import plotly.express as px
import streamlit as st

from src import database as db
from src.ui import PALETTE, hero, kpi, section, style

hero("Dashboard", "Your invoice spending at a glance")
df = db.get_invoices(st.session_state.user["id"])
if df.empty:
    st.info("No invoices yet. Go to **Upload Invoice** to add your first ones.")
    st.stop()

df["date"] = pd.to_datetime(df["date"])

# ---------- filters ----------
f1, f2 = st.columns([2, 1])
first, last = df.date.min().date(), df.date.max().date()
period = f1.date_input("Date range", (first, last), min_value=first, max_value=last)
chosen = f2.multiselect("Categories", sorted(df.category.unique()), placeholder="All categories")
if isinstance(period, tuple) and len(period) == 2:
    df = df[(df.date.dt.date >= period[0]) & (df.date.dt.date <= period[1])]
if chosen:
    df = df[df.category.isin(chosen)]
if df.empty:
    st.warning("No invoices match these filters.")
    st.stop()

df["month"] = df.date.dt.strftime("%Y-%m")
total = df.amount.sum() or 1
by_category = df.groupby("category", as_index=False).amount.sum().sort_values("amount", ascending=False)
monthly = df.groupby("month", as_index=False).amount.sum().sort_values("month")

change = ""
if len(monthly) > 1 and monthly.amount.iloc[-2]:
    now, before = monthly.amount.iloc[-1], monthly.amount.iloc[-2]
    change = f"{'▲' if now >= before else '▼'} {abs(now - before) / before:.0%} vs last month"

# ---------- KPI cards ----------
cards = [
    ("🧾", "Total invoices", f"{len(df):,}", "#6C63FF", f"{df.vendor.nunique()} vendors"),
    ("💰", "Total spent", f"₹{df.amount.sum():,.0f}", "#00C2A8", change),
    ("🏷️", "Total tax", f"₹{df.tax.sum():,.0f}", "#FFB547", f"{df.tax.sum() / total:.0%} of spending"),
    ("📊", "Average invoice", f"₹{df.amount.mean():,.0f}", "#FF6B9D", f"Highest ₹{df.amount.max():,.0f}"),
    ("🏆", "Top category", by_category.category.iloc[0], "#4DA3FF", f"₹{by_category.amount.iloc[0]:,.0f}"),
]
for col, card in zip(st.columns(5), cards):
    col.markdown(kpi(*card), unsafe_allow_html=True)

# ---------- insights ----------
section("💡 Quick insights")
biggest = df.loc[df.amount.idxmax()]
busiest = monthly.loc[monthly.amount.idxmax()]
insights = [
    f"<b>{by_category.category.iloc[0]}</b> is your biggest spending area, "
    f"{by_category.amount.iloc[0] / total:.0%} of the total.",
    f"The highest invoice is <b>₹{biggest.amount:,.0f}</b> from <b>{biggest.vendor}</b>.",
    f"<b>{busiest.month}</b> was your busiest month with <b>₹{busiest.amount:,.0f}</b> spent.",
]
for col, text in zip(st.columns(3), insights):
    col.markdown(f"<div class='insight'>{text}</div>", unsafe_allow_html=True)

# ---------- charts ----------
section("📈 Spending trends")
left, right = st.columns(2)
left.plotly_chart(style(px.pie(by_category, names="category", values="amount", hole=0.6,
                               title="Spending by category", color_discrete_sequence=PALETTE)),
                  use_container_width=True)
right.plotly_chart(style(px.area(monthly, x="month", y="amount", markers=True, line_shape="spline",
                                 title="Monthly spending", color_discrete_sequence=PALETTE)),
                   use_container_width=True)

section("🏢 Vendors and categories")
left, right = st.columns(2)
left.plotly_chart(style(px.treemap(df, path=["category", "vendor"], values="amount",
                                   title="Where the money goes (category → vendor)",
                                   color_discrete_sequence=PALETTE)), use_container_width=True)
vendors = df.groupby("vendor", as_index=False).amount.sum().nlargest(8, "amount")
right.plotly_chart(style(px.bar(vendors, x="amount", y="vendor", orientation="h", title="Top 8 vendors",
                                color="amount", color_continuous_scale=["#4DA3FF", "#6C63FF"])),
                   use_container_width=True)

section("🔥 Patterns and AI quality")
left, right = st.columns(2)
heat = df.pivot_table(index="category", columns="month", values="amount", aggfunc="sum", fill_value=0)
left.plotly_chart(style(px.imshow(heat, aspect="auto", title="Spending heatmap (category × month)",
                                  color_continuous_scale=["#141925", "#6C63FF", "#00C2A8"])),
                  use_container_width=True)
right.plotly_chart(style(px.histogram(df, x="confidence", nbins=10, title="AI prediction confidence",
                                      color_discrete_sequence=["#00C2A8"])), use_container_width=True)

# ---------- recent invoices ----------
section("🧾 Recent invoices")
recent = df.sort_values("date", ascending=False).head(10)[
    ["date", "vendor", "invoice_no", "category", "amount", "confidence"]].copy()
recent["confidence"] = recent["confidence"] * 100
st.dataframe(recent, use_container_width=True, hide_index=True, column_config={
    "date": st.column_config.DateColumn("Date", format="DD MMM YYYY"),
    "amount": st.column_config.NumberColumn("Amount", format="₹%.2f"),
    "confidence": st.column_config.ProgressColumn("AI confidence", min_value=0, max_value=100, format="%.0f%%"),
})