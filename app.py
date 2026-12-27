import os
import sqlite3

import streamlit as st

from agent_triage import run_agent, save_triaged_ticket, DB_PATH


def is_saved(ticket_id):
    conn = sqlite3.connect(DB_PATH)
    row = conn.execute("SELECT ticket_id FROM triaged_tickets WHERE ticket_id = ?", (ticket_id,)).fetchone()
    conn.close()
    return row is not None


st.title("FDE Copilot")
password = st.text_input("Password", type="password")
if password != os.getenv("APP_PASSWORD"):
    st.warning("Please enter the correct password.")
    st.stop()

ticket_id = st.text_input("Ticket ID", value="T-205")
ticket = st.text_area("Paste a support ticket")
clicked = st.button("Analyze Ticket")

if clicked:
    st.session_state["result"] = None                   # forget the old ticket
    if ticket.strip() == "":
        st.warning("Please enter a ticket first.")
    elif is_saved(ticket_id):
        st.error(ticket_id + " already exists. Please use a new ID.")
    else:
        steps = []
        drafts = []
        with st.spinner("The agent is working..."):
            answer = run_agent("New ticket " + ticket_id + ": " + ticket, steps=steps, drafts=drafts)
        st.session_state["result"] = {"answer": answer, "steps": steps, "drafts": drafts}

result = st.session_state.get("result")
if result is not None:
    if len(result["drafts"]) > 0:
        draft = result["drafts"][0]
        st.info(result["answer"])
        st.write("Priority:", draft["priority"], "| Category:", draft["category"])
        st.write("Summary:", draft["summary"])

        if st.button("Approve and save"):
            saved = save_triaged_ticket(draft["ticket_id"], draft["ticket"], draft["priority"], draft["category"], draft["summary"])
            if "saved" in saved:
                st.success(draft["ticket_id"] + " is saved.")
            else:
                st.error(saved["error"])
            st.session_state["result"] = None

        elif st.button("Reject"):
            st.warning("Rejected. Nothing was saved.")
            st.session_state["result"] = None
        else:
            st.write("Status: Draft. Not saved yet.")
    else:
        st.warning(result["answer"])                    # the agent has a question

    with st.expander("See the agent's steps"):
        for step in result["steps"]:
            st.write("Tool:", step["tool"])
            st.json({"input": step["input"], "result": step["result"]})