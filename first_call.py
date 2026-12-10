from dotenv import load_dotenv
from anthropic import Anthropic

load_dotenv()
client = Anthropic()

MODEL = "claude-haiku-5-5"
question = "In one sentence, what is the difference between HTTP 401 and 403?"
response = client.messages.create(
    model=MODEL,
    max_tokens=200,
    messages=[
        {"role": "user", "content": question}
    ],
)    

print(response.content[0].text)
print("model", response.model)
print("Tokens in:", response.usage.input_tokens, "| out:", response.usage.output_tokens)