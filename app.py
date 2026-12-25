import sqlite3

import streamlit as st

from agent_triage import run_agent, DB_PATH


def is_saved(ticket_id):
    conn = sqlite3.connect(DB_PATH)
    row = conn.execute("SELECT ticket_id FROM triaged_tickets WHERE ticket_id = ?", (ticket_id,)).fetchone()
    conn.close()
    return row is not None                      # True = found, False = not found


st.title("FDE Copilot")

ticket_id = st.text_input("Ticket ID", value="T-201")
ticket = st.text_area("Paste a support ticket")
clicked = st.button("Analyze Ticket")

if clicked:
    if ticket.strip() == "":
        st.warning("Please enter a ticket first.")
    elif is_saved(ticket_id):                         # 1: which ID do we check?
        st.error(ticket_id + " already exists. Please use a new ID.")
    else:
        steps = []                                  # an empty notebook
        with st.spinner("The agent is working..."):
            answer = run_agent("New ticket " + ticket_id + ": " + ticket, steps=steps)   # 1: give the notebook to the agent
        if is_saved(ticket_id):
            st.success(answer)
        else:
            st.warning(answer)

        with st.expander("See the agent's steps"):
            for step in steps:                        # 2: read the notebook, one step at a time
                st.write("Tool:", step["tool"])
                st.json({"input": step["input"], "result": step["result"]})