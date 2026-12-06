import csv
import datetime
import sys
from pathlib import Path

import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))  # taake sahulat_faq package import ho sake

from sahulat_faq.main import ask
from sahulat_faq.tools import custom_tool

HISTORY_PATH = ROOT / "history.csv"
TICKETS_PATH = ROOT / "tickets.csv"

st.set_page_config(page_title="Sahulat Support Agent", page_icon="🤝")
st.title("🤝 Sahulat Support Agent")
st.caption("Ask about Sahulat policies in English or Roman Urdu. Hard cases become support tickets.")


def save_history(question, answer, tool_calls):
    new_file = not HISTORY_PATH.exists()
    with open(HISTORY_PATH, "a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if new_file:
            w.writerow(["time", "customer", "question", "answer", "tool_calls"])
        w.writerow([datetime.datetime.now(), customer_name, question, answer, str(tool_calls)])


# ---------- Sidebar ----------
with st.sidebar:
    st.header("Customer")
    customer_name = st.text_input("Your name", value="Guest")
    if st.button("Clear chat"):
        st.session_state.messages = []
        st.rerun()

if "messages" not in st.session_state:
    st.session_state.messages = []

tab_chat, tab_tickets, tab_history = st.tabs(["💬 Chat", "🎫 Tickets", "🕘 History"])

# ---------- Chat ----------
with tab_chat:
    for m in st.session_state.messages:
        with st.chat_message(m["role"]):
            st.write(m["content"])
            if m.get("tools"):
                with st.expander("🔧 Tool calls"):
                    st.json(m["tools"])

    user_input = st.chat_input("Apna sawal likhein...")

    if user_input is not None:
        if not user_input.strip():
            st.warning("Please type a question.")
        else:
            st.session_state.messages.append({"role": "user", "content": user_input})
            with st.chat_message("user"):
                st.write(user_input)

            custom_tool.TOOL_LOG.clear()
            try:
                with st.spinner("Checking the FAQ..."):
                    message = f"Customer name: {customer_name}\nMessage: {user_input.strip()}"
                    answer = ask(message)
            except Exception as e:
                answer = "Sorry, something went wrong. Please try again in a moment."
                st.error(f"Technical details: {e}")

            calls = list(custom_tool.TOOL_LOG)
            with st.chat_message("assistant"):
                st.write(answer)
                if calls:
                    with st.expander("🔧 Tool calls"):
                        st.json(calls)

            st.session_state.messages.append(
                {"role": "assistant", "content": answer, "tools": calls}
            )
            save_history(user_input.strip(), answer, calls)

# ---------- Tickets ----------
with tab_tickets:
    if TICKETS_PATH.exists():
        st.dataframe(pd.read_csv(TICKETS_PATH), use_container_width=True)
    else:
        st.info("No tickets yet.")

# ---------- History ----------
with tab_history:
    if HISTORY_PATH.exists():
        st.dataframe(pd.read_csv(HISTORY_PATH), use_container_width=True)
    else:
        st.info("No history yet.")