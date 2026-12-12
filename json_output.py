import json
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
tickets = ["Since 9 AM, none of our 200 users can log in to the production app. We get a 500 error.",
            "The export to PDF button is broken, but we can export to CSV instead.",
            "How do I change my profile picture?"]


    #ticket = "The export to PDF button is broken, but we can export to CSV instead."
    #ticket = "How do I change my profile picture?"
for ticket in tickets:
    print("Ticket:", ticket)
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

    print("Raw reply:", text)
    data = json.loads(text)

    print("Priority:", data["priority"])          
    print("Category:", data["category"])
    print("Summary:", data["summary"])

    if data["priority"] == "P1":           
        print("🚨 Alert the on-call engineer!")

    print("-" * 40)