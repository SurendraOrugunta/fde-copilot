from dotenv import load_dotenv
from anthropic import Anthropic

load_dotenv()
client = Anthropic()
MODEL = "claude-haiku-5-5"

tools = [
    {
        "name": "get_ticket_status",
        "description": "Get the current status of a support ticket by its ID, for example T-101.",
        "input_schema": {
            "type": "object",
            "properties": {
                "ticket_id": {"type": "string", "description": "The ticket ID, like T-101"}
            },
            "required": ["ticket_id"],
        },
    }
]

response = client.messages.create(
    model=MODEL,
    max_tokens=300,
    tools=tools,                                   # 1: give Claude the tool list
    messages=[{"role": "user", "content": "What is a support ticket?"}],
)

print("Stop reason:", response.stop_reason)
for block in response.content:
    print("Block type:", block.type)
    if block.type == "tool_use":                      # 2: the block where Claude asks for a tool
        print("Tool:", block.name)
        print("Input:", block.input)