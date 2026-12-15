from dotenv import load_dotenv
from anthropic import Anthropic

load_dotenv()
client = Anthropic()
MODEL = "claude-haiku-5-5"

docs = [
    "Error 401: The API key is invalid or expired. Create a new key in Settings > API Keys.",
    "Error 429: Too many requests. Wait 60 seconds and retry. Upgrade the plan for higher limits.",
    "Test timeout: Increase the step timeout in Test Settings > Timeouts (default 30 s).",
    "Element not found: Use a more stable locator, like an ID, instead of XPath.",
]


question = "my test fails with element not found"
#question = "my locator cannot find the button"

SYSTEM_PROMPT = (
    "You are a Testsigma support assistant. "
    "Answer ONLY using the document given. "
    "If the document does not answer the question, reply exactly: I don't know. "
    "Max 30 words."
)

best_doc = ""
best_score = 0

for doc in docs:
    score = 0
    for word in question.split():          # 1: split the question into words
        if word in doc.lower():
            score = score + 1          # 2: one more matching word
    print(score, "|", doc)
    if score > best_score:             # 3: is this doc better than the best so far?
        best_score = score
        best_doc = doc

print("Best match:", best_doc)


prompt = "Document: " + best_doc + "\nQuestion: " + question     # 1: the doc we found

response = client.messages.create(
    model=MODEL,
    max_tokens=200,
    system=SYSTEM_PROMPT,
    messages=[{"role": "user", "content": prompt}],               # 2
)

for block in response.content:
    if block.type == "text":
        print("Answer:", block.text)

