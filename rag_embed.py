from dotenv import load_dotenv
from anthropic import Anthropic
from sentence_transformers import SentenceTransformer

load_dotenv()
client = Anthropic()
MODEL = "claude-haiku-5-5"
embedder = SentenceTransformer("all-MiniLM-L6-v2")   # the search model (not Claude)

docs = [
    "Error 401: The API key is invalid or expired. Create a new key in Settings > API Keys.",
    "Error 429: Too many requests. Wait 60 seconds and retry. Upgrade the plan for higher limits.",
    "Test timeout: Increase the step timeout in Test Settings > Timeouts (default 30 s).",
    "Element not found: Use a more stable locator, like an ID, instead of XPath.",
]

question = "my locator cannot find the button"
#question = "how do I reset my password"

SYSTEM_PROMPT = (
    "You are a Testsigma support assistant. "
    "Answer ONLY using the document given. "
    "If the document does not answer the question, reply exactly: I don't know. "
    "Speak directly to the customer. Don't mention the document. "
    "Max 30 words."
)

doc_vectors = embedder.encode(docs)              # all docs → numbers
question_vector = embedder.encode(question)      # question → numbers

scores = embedder.similarity(question_vector, doc_vectors)[0]    # 1: compare with all docs

for i in range(len(docs)):
    print(round(float(scores[i]), 2), "|", docs[i])

best_index = int(scores.argmax())                # position of the highest score
best_doc = docs[best_index]                      # 2
print("Best match:", best_doc)

best_score = float(scores[best_index])
THRESHOLD = 0.35                                   # 1: pick a number between 0.28 and 0.45

if best_score < THRESHOLD:
    print("No matching doc (score", round(best_score, 2), "). Connecting you to a support engineer.")
else:
    prompt = "Document: " + best_doc + "\nQuestion: " + question

    response = client.messages.create(
        model=MODEL,
        max_tokens=200,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": prompt}],
    )

    for block in response.content:
        if block.type == "text":
            print("Answer:", block.text)