from dotenv import load_dotenv
from anthropic import Anthropic

load_dotenv()
client = Anthropic()

MODEL = "claude-haiku-5-5"
SYSTEM_PROMPT = (
    "You are a senior technical escalation engineer. "
    "The reader is a support engineer, not a developer. "
    "Answer in max 3 bullet points, max 15 words each. "
    "Use simple English. No introduction, no summary, no bold text."
)
question = "A customer gets HTTP 403 when calling our API. What should I check first?"

response = client.messages.create(
    model=MODEL,
    max_tokens=1000,
    system=SYSTEM_PROMPT,
    messages=[
        {"role": "user", "content": question}
    ],
)    

for block in response.content:
    if block.type == "text":
        print(block.text)
        

print("model", response.model)
print("Tokens in:", response.usage.input_tokens, "| out:", response.usage.output_tokens)
print("Stop reason:", response.stop_reason)