import json
import sqlite3
from dotenv import load_dotenv
from anthropic import Anthropic

load_dotenv()
client = Anthropic()

MODEL = "claude-haiku-5-5"
SYSTEM_PROMPT = (
    "You are a support ticket classifier. "
    "Reply ONLY with valid JSON. No other text, no code fences. "
    'Use exactly this format: {"priority": "P1", "category": "login", "summary": "one short sentence"}. '
    "Priority rules: P1 = production down or many users blocked. "
    "P2 = a feature is broken but there is a workaround. "
    "P3 = a question or a small issue."
)

tickets = [
    "Since 9 AM, none of our 200 users can log in to the production app. We get a 500 error.",
    "The export to PDF button is broken, but we can export to CSV instead.",
    "How do I change my profile picture?",
]

conn = sqlite3.connect("fde.db")
conn.execute(
    "CREATE TABLE IF NOT EXISTS triaged_tickets "
    "(id INTEGER PRIMARY KEY, ticket TEXT, priority TEXT, category TEXT, summary TEXT)"
)

for ticket in tickets:
    response = client.messages.create(
        model=MODEL,
        max_tokens=300,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": ticket}],
    )

    text = ""
    for block in response.content:
        if block.type == "text":
            text = text + block.text

    data = json.loads(text)

    conn.execute(
        "INSERT INTO triaged_tickets (ticket, priority, category, summary) VALUES (?, ?, ?, ?)",
        (ticket, data["priority"], data["category"], data["summary"]),       # 1. which key?
    )
    print("Saved:", data["priority"], "-", data["summary"])

conn.commit()        # 2. save ALL the inserts
conn.close()        # 3. close