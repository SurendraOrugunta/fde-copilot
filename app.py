import streamlit as st

from agent_triage import run_agent                            # 1: which function runs the agent?

st.title("FDE Copilot")

ticket_id = st.text_input("Ticket ID", value="T-201")
ticket = st.text_area("Paste a support ticket")
clicked = st.button("Analyze Ticket")

if clicked:
    if ticket.strip() == "":
        st.warning("Please enter a ticket first.")
    else:
        with st.spinner("The agent is working..."):
            answer = run_agent("New ticket " + ticket_id + ": " + ticket)   # 2: the ID from the page
        st.success(answer)                                 # 3: show the agent's answer