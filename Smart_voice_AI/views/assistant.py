import streamlit as st

from src import database as db
from src.assistant import answer
from src.ui import hero

hero("AI Assistant", "Ask questions about your invoices in plain English")
st.caption("For example: 'total electricity bill' or 'invoices above 10000'.")
history = st.session_state.setdefault("chat", [])

for message in history:
    with st.chat_message(message["role"]):
        st.write(message["text"])
        if message.get("table") is not None:
            st.dataframe(message["table"], use_container_width=True, hide_index=True)

if question := st.chat_input("Ask a question about your invoices"):
    history.append({"role": "user", "text": question})
    text, table = answer(db.get_invoices(st.session_state.user["id"]), question)
    history.append({"role": "assistant", "text": text, "table": table})
    st.rerun()