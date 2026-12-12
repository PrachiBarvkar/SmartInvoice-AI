import streamlit as st

PALETTE = ["#6C63FF", "#00C2A8", "#FF6B9D", "#FFB547", "#4DA3FF", "#9B6BFF", "#FF7A59"]


def hero(title: str, subtitle: str) -> None:
    st.markdown(f"<div class='hero'><h1>{title}</h1><p>{subtitle}</p></div>", unsafe_allow_html=True)


def style(fig, height: int = 380):
    fig.update_layout(template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                      colorway=PALETTE, height=height, margin=dict(l=10, r=10, t=50, b=10), title_font_size=16)
    return fig


def kpi(icon: str, label: str, value: str, color: str = "#6C63FF", note: str = "") -> str:
    return (f"<div class='kpi' style='--accent:{color}'><div class='kpi-icon'>{icon}</div><div>"
            f"<div class='kpi-label'>{label}</div><div class='kpi-value'>{value}</div>"
            f"<div class='kpi-note'>{note}</div></div></div>")


def section(title: str) -> None:
    st.markdown(f"<div class='section-title'>{title}</div>", unsafe_allow_html=True)
