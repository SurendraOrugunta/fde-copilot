
from dotenv import load_dotenv
import anthropic
from anthropic import Anthropic

load_dotenv()

client = Anthropic(max_retries=3, timeout=30)

MODEL = "claude-haiku-5-5"
SYSTEM_PROMPT = (
    "You are a senior technical escalation engineer. "
    "The reader is a support engineer, not a developer. "
    "Answer in max 3 bullet points, max 15 words each. "
    "Use simple English. No introduction, no summary, no bold text."
)
question = "A customer gets HTTP 403 when calling our API. What should I check first?"

if question == "":
    print("Please type a question.")
    exit(1)

try:
    response = client.messages.create(
        model=MODEL,
        max_tokens=1000,
        system=SYSTEM_PROMPT,
        messages=[
            {"role": "user", "content": question}
        ],
    )
except anthropic.NotFoundError:
    print("404: Model not found. Check the MODEL name.")
    exit(1)

except anthropic.APIConnectionError:
    print("Network problem. Check your internet connection.")
    exit(1)
except anthropic.AuthenticationError:
    print("401: Authentication failed. Check your API key.")
    exit(1)
except anthropic.RateLimitError:
    print("429: Rate limit exceeded. Slow down your requests.")
    exit(1)

except anthropic.APIStatusError as e:
    print("API error", e.status_code, ":", e.message)
    exit(1)

for block in response.content:
    if block.type == "text":
        print(block.text)


print("model", response.model)
print("Tokens in:", response.usage.input_tokens, "| out:", response.usage.output_tokens)
print("Stop reason:", response.stop_reason)