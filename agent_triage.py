import json
import sqlite3
from pathlib import Path

import chromadb
from anthropic import Anthropic
from dotenv import load_dotenv
from sentence_transformers import SentenceTransformer

BASE_DIR = Path(__file__).parent
DB_PATH = BASE_DIR / "fde.db"
CHROMA_PATH = BASE_DIR / "chroma_db"

load_dotenv()
client = Anthropic()
MODEL = "claude-haiku-5-5"
embedder = SentenceTransformer("all-MiniLM-L6-v2")
collection = chromadb.PersistentClient(path=str(CHROMA_PATH)).get_collection(name="help_docs")
THRESHOLD = 0.30
MAX_ROUNDS = 5
CATEGORIES = ["login", "api", "timeout", "locator", "export", "parallel", "account", "outage", "other"]

SYSTEM_PROMPT = (
    "You are a support triage agent for Testsigma. "
    "For each new ticket: first search the help docs, then save the ticket with save_triaged_ticket. "
    "Priority rules: P1 = many users blocked or production down. "
    "P2 = a feature is broken, or there is a workaround. "
    "P3 = a question or a small issue. "
    "Never change existing tickets. "
    "A workaround counts only if the customer says something already works, for example it passes on retry. A fix suggested by the help docs is not a workaround. If there is a workaround, the priority is P2, even when the number of affected users is unknown. Only when there is no workaround and you cannot tell whether a problem is P1 or P2, do not save the ticket. Instead, ask the customer one short question to get the missing information. "
    "Final answer: plain text, max 3 short sentences, no Markdown."
)



# ---- Tool 1 (read): help docs from ChromaDB ----
def search_help_docs(query):
    vector = embedder.encode(query)
    results = collection.query(query_embeddings=[vector.tolist()], n_results=1)
    score = 1 - results["distances"][0][0]
    if score < THRESHOLD:
        return {"result": "No matching help article found"}
    return {"article": results["documents"][0][0], "score": round(score, 2)}

# ---- Tool 2 (write): save a new ticket to SQLite ----
def save_triaged_ticket(ticket_id, ticket, priority, category, summary):
    if priority not in ["P1", "P2", "P3"]:
        return {"error": "Invalid priority: " + priority}
    if category not in CATEGORIES:
        return {"error": "Invalid category: " + category}
    conn = sqlite3.connect(DB_PATH)
    try:
        conn.execute(
            "INSERT INTO triaged_tickets (ticket_id, ticket, priority, category, summary) VALUES (?, ?, ?, ?, ?)",
            (ticket_id, ticket, priority, category, summary),
        )
        conn.commit()
        return {"saved": ticket_id}
    except sqlite3.IntegrityError:
        return {"error": "Ticket " + ticket_id + " already exists. Not overwritten."}
    finally:
        conn.close()

tools = [
    {
        "name": "search_help_docs",
        "description": "Search the help documentation for how-to and troubleshooting answers.",
        "input_schema": {
            "type": "object",
            "properties": {"query": {"type": "string", "description": "What to search for, in a few words"}},
            "required": ["query"],
        },
    },
    {
        "name": "save_triaged_ticket",
        "description": "Save a NEW triaged ticket to the database. Use it once per ticket, after searching the help docs.",
        "input_schema": {
            "type": "object",
            "properties": {
                "ticket_id": {"type": "string", "description": "The new ticket ID, like T-104"},
                "ticket": {"type": "string", "description": "The original customer message"},
                "priority": {"type": "string", "enum": ["P1", "P2", "P3"]},                       # 1: the only 3 allowed values
                "category": {"type": "string", "enum": CATEGORIES},                            # 2: the allowed categories
                "summary": {"type": "string", "description": "One short sentence"},
            },
            "required": ["ticket_id", "ticket", "priority", "category", "summary"],
        },
    },
]
def run_agent(new_ticket, ask_human=False):          # 1: the default: don't ask                                          # 1: name it run_agent
    print("Ticket:", new_ticket)
    messages = [{"role": "user", "content": new_ticket}]
    

    for round_number in range(1, MAX_ROUNDS + 1):
        response = client.messages.create(
            model=MODEL, max_tokens=500, system=SYSTEM_PROMPT, tools=tools, messages=messages,
        )
        if response.stop_reason != "tool_use":
            break

        messages.append({"role": "assistant", "content": response.content})
        tool_results = []
        for block in response.content:
            if block.type == "tool_use":
                print("Round", round_number, "→", block.name, block.input)
                if block.name == "search_help_docs":
                    result = search_help_docs(block.input["query"])
                elif block.name == "save_triaged_ticket":
                    i = block.input
                    approved = True
                    if ask_human:
                        print("   ✋ Agent wants to save:", i["ticket_id"], i["priority"], i["category"], "-", i["summary"])
                        answer = input("   Approve? (y/n): ")                      # 2: read what the user types
                        approved = (answer.strip().lower() == "y")
                    if approved:
                        result = save_triaged_ticket(i["ticket_id"], i["ticket"], i["priority"], i["category"], i["summary"])
                    else:
                        result = {"error": "Rejected by a human reviewer. Not saved."}
                else:
                    result = {"error": "Unknown tool: " + block.name}
                print("   Result:", result)
                tool_results.append({
                    "type": "tool_result",
                    "tool_use_id": block.id,
                    "content": json.dumps(result),
                })
        messages.append({"role": "user", "content": tool_results})

    final_text = ""
    for block in response.content:
        if block.type == "text":
            final_text = final_text + block.text
    print("Final answer:", final_text)
    return final_text                                              # 2: send the answer back to the caller

if __name__ == "__main__":
        run_agent("New ticket T-109: Users get a 401 error when calling the API since this morning.", ask_human=True)