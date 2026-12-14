from dotenv import load_dotenv
from anthropic import Anthropic

load_dotenv()
client = Anthropic()
MODEL = "claude-haiku-5-5"

SYSTEM_PROMPT = (
    "You are a senior support engineer. "
    "For the log error you get, reply in exactly 2 lines: "
    "Meaning: <what went wrong, max 15 words> "
    "Next step: <what to check first, max 15 words>"
)

logs = [
    "10:01 INFO User login started",
    "10:02 ERROR 401 Unauthorized: invalid API token",
    "10:03 INFO Test run started",
    "10:04 ERROR Connection timed out to staging.customer.com",
    "10:05 INFO Test run finished",
]

for line in logs:
    if "ERROR" in line:                 # 1: keep only error lines
        print("Log:", line)
        response = client.messages.create(
            model=MODEL,
            max_tokens=200,
            system=SYSTEM_PROMPT,               # 2
            messages=[{"role": "user", "content": line}],   # 3
        )
        for block in response.content:
            if block.type == "text":
                print(block.text)      # 4
        print("-" * 40)