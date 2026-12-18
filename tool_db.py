import json
import sqlite3
from dotenv import load_dotenv
from anthropic import Anthropic

load_dotenv()
client = Anthropic()
MODEL = "claude-haiku-5-5"

SYSTEM_PROMPT = (
    "You are a Testsigma support assistant. "
    "Use the tools to get real ticket data. Never guess ticket details. "
    "Answer in 1 or 2 short sentences."
)

# ---- The REAL function (our code, not Claude) ----
def get_ticket_details(ticket_id):
    conn = sqlite3.connect("fde.db")
    cursor = conn.execute(
        "SELECT ticket_id, priority, category, summary FROM triaged_tickets WHERE ticket_id = ?",
        (ticket_id,),
    )
    row = cursor.fetchone()                      # one row, or None if not found
    conn.close()
    if row is None:
        return {"error": "Ticket " + ticket_id + " not found"}
    return {"ticket_id": row[0], "priority": row[1], "category": row[2], "summary": row[3]}

# ---- The tool DESCRIPTION (what Claude sees) ----
tools = [
    {
        "name": "get_ticket_details",
        "description": "Get the priority, category and summary of a support ticket by its ID, for example T-101.",
        "input_schema": {
            "type": "object",
            "properties": {
                "ticket_id": {"type": "string", "description": "The ticket ID, like T-101"}
            },
            "required": ["ticket_id"],
        },
    }
]

question = "What is the priority of ticket T-102, and what is it about?"
#question = "What is the priority of ticket T-999?"
messages = [{"role": "user", "content": question}]

# ---- Round 1: Claude decides ----
response = client.messages.create(
    model=MODEL, max_tokens=500, system=SYSTEM_PROMPT, tools=tools, messages=messages,
)
print("Round 1 stop reason:", response.stop_reason)

if response.stop_reason == "tool_use":
    messages.append({"role": "assistant", "content": response.content})   # save Claude's request

    tool_results = []
    for block in response.content:
        if block.type == "tool_use":
            print("Claude asks:", block.name, block.input)
            result = get_ticket_details(block.input["ticket_id"])                 # 1: run OUR function
            print("Our code returns:", result)
            tool_results.append({
                "type": "tool_result",
                "tool_use_id": block.id,                          # 2: link the result to Claude's request
                "content": json.dumps(result),
            })

    messages.append({"role": "user", "content": tool_results})     # send the results back

    # ---- Round 2: Claude answers with the real data ----
    response = client.messages.create(
        model=MODEL, max_tokens=500, system=SYSTEM_PROMPT, tools=tools, messages=messages,   # 3
    )
    print("Round 2 stop reason:", response.stop_reason)

for block in response.content:
    if block.type == "text":
        print("Answer:", block.text)