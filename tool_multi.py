import json
import sqlite3
import chromadb
from dotenv import load_dotenv
from anthropic import Anthropic
from sentence_transformers import SentenceTransformer

load_dotenv()
client = Anthropic()
MODEL = "claude-haiku-5-5"
embedder = SentenceTransformer("all-MiniLM-L6-v2")
collection = chromadb.PersistentClient(path="chroma_db").get_collection(name="help_docs")
THRESHOLD = 0.30
MAX_ROUNDS = 5

SYSTEM_PROMPT = (
    "You are a Testsigma support assistant. "
    "Use get_ticket_details for questions about a specific ticket ID. "
    "Use search_help_docs for how-to or troubleshooting questions. "
    "Never guess. Answer in 1 to 3 short sentences."
)

# ---- Tool 1: tickets from SQLite ----
def get_ticket_details(ticket_id):
    conn = sqlite3.connect("fde.db")
    cursor = conn.execute(
        "SELECT ticket_id, priority, category, summary FROM triaged_tickets WHERE ticket_id = ?",
        (ticket_id,),
    )
    row = cursor.fetchone()
    conn.close()
    if row is None:
        return {"error": "Ticket " + ticket_id + " not found"}
    return {"ticket_id": row[0], "priority": row[1], "category": row[2], "summary": row[3]}

# ---- Tool 2: help docs from ChromaDB ----
def search_help_docs(query):
    vector = embedder.encode(query)
    results = collection.query(query_embeddings=[vector.tolist()], n_results=1)
    score = 1 - results["distances"][0][0]
    if score < THRESHOLD:
        return {"result": "No matching help article found"}
    return {"article": results["documents"][0][0], "score": round(score, 2)}

tools = [
    {
        "name": "get_ticket_details",
        "description": "Get the priority, category and summary of a support ticket by its ID, for example T-101.",
        "input_schema": {
            "type": "object",
            "properties": {"ticket_id": {"type": "string", "description": "The ticket ID, like T-101"}},
            "required": ["ticket_id"],
        },
    },
    {
        "name": "search_help_docs",
        "description": "Search the help documentation for how-to and troubleshooting answers.",
        "input_schema": {
            "type": "object",
            "properties": {"query": {"type": "string", "description": "What to search for, in a few words"}},
            "required": ["query"],
        },
    },
]

questions = [
    "What is the priority of ticket T-102?",
    "How do I reset my password?",
    "Ticket T-101 is about a login problem. What is its priority, and what does the help doc say about login errors?",
]

for question in questions:
    print("=" * 60)
    print("Question:", question)
    messages = [{"role": "user", "content": question}]

    for round_number in range(1, MAX_ROUNDS + 1):          # safety limit: max 5 rounds
        response = client.messages.create(
            model=MODEL, max_tokens=500, system=SYSTEM_PROMPT, tools=tools, messages=messages,
        )
        if response.stop_reason != "tool_use":                  # 1: no more tool requests → done
            break

        messages.append({"role": "assistant", "content": response.content})
        tool_results = []
        for block in response.content:
            if block.type == "tool_use":
                print("  Round", round_number, "→ Claude asks:", block.name, block.input)
                if block.name == "get_ticket_details":
                    result = get_ticket_details(block.input["ticket_id"])
                elif block.name == "search_help_docs":
                    result = search_help_docs(block.input["query"])
                else:
                    result = {"error": "Unknown tool: " + block.name}
                tool_results.append({
                    "type": "tool_result",
                    "tool_use_id": block.id,
                    "content": json.dumps(result),
                })
        messages.append({"role": "user", "content": tool_results})

    for block in response.content:
        if block.type == "text":
            print("Answer:", block.text)