# FDE Copilot

FDE Copilot is an AI agent that helps support engineers triage support tickets.
It searches the help docs, suggests a priority (P1, P2, or P3), and saves the ticket only after a human approves it.

**Live demo:** https://fde-copilot-surendra.streamlit.app (password on request)

## How it works
1. The user pastes a support ticket.
2. The agent searches the help docs for a matching article.
3. If important information is missing, the agent asks a question.
4. Otherwise, it creates a draft with a priority, category, and summary.
5. A human clicks **Approve and save** or **Reject**.

## Built with
- **Python**: the main language
- **Claude API**: the AI model that reads the ticket and decides what to do
- **ChromaDB**: stores the help articles and finds them by meaning (RAG)
- **SQLite**: stores the approved tickets
- **Streamlit**: the web page
- **Docker**: runs the app the same way on any machine
- **MCP**: `mcp_server.py` lets AI tools such as Claude Code look up tickets and search the help docs

## Setup
1. Create a virtual environment: `python3.14 -m venv .venv`
2. Activate it: `source .venv/bin/activate`
3. Install the packages: `pip install -r requirements.txt`
4. Copy `.env.example` to `.env`, and add your API key and an app password
5. Run the app: `streamlit run app.py --server.address localhost`

## Testing
- `eval_agent.py` checks that the agent chooses the right priority (4 of 4 cases pass).
- `eval_answers.py` checks the answers from the help docs (6 of 6 cases pass).
- I run the tests several times after each prompt change, because AI answers can change between runs.

## Limits and next steps
- The help docs are a small sample, and all the tickets are made up.
- Tickets saved in the live demo may be lost when the app restarts. For real use, I would use a hosted database.
- The demo has one shared password. For real users, I would add single sign-on.