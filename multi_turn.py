from dotenv import load_dotenv
from anthropic import Anthropic

load_dotenv()
client = Anthropic()

MODEL = "claude-haiku-5-5"
response = client.messages.create(
model=MODEL,
max_tokens=200,
messages=[
    {"role": "user", "content": "What is my name, and what do I work on?"},
],

)

for block in response.content:
    if block.type == "text":
        print(block.text)
print("model", response.model)
print("Tokens in:", response.usage.input_tokens, "| out:", response.usage.output_tokens)