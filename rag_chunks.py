from dotenv import load_dotenv
from anthropic import Anthropic
from sentence_transformers import SentenceTransformer

load_dotenv()
client = Anthropic()
MODEL = "claude-haiku-5-5"
embedder = SentenceTransformer("all-MiniLM-L6-v2")
THRESHOLD = 0.35

SYSTEM_PROMPT = (
    "You are a Testsigma support assistant. "
    "Answer ONLY using the document given. "
    "If the document does not answer the question, reply exactly: I don't know. "
    "Speak directly to the customer. Don't mention the document. "
    "Max 30 words."
)

with open("help_doc.txt") as f:
    chunks = f.read().split("\n\n")

chunk_vectors = embedder.encode(chunks)          # 1: turn all chunks into numbers (only ONCE)

questions = [
    "how do I reset my password",                 # failed yesterday (no doc)
    "my locator cannot find the button",
    "how do I export a report to PDF",            # not in the doc
]

for question in questions:
    print("Question:", question)
    question_vector = embedder.encode(question)
    scores = embedder.similarity(question_vector, chunk_vectors)[0]

    best_index = int(scores.argmax())
    best_score = float(scores[best_index])
    best_chunk = chunks[best_index]                      # 2
    print("Best chunk:", best_index, "| score:", round(best_score, 2))

    if best_score < THRESHOLD:
        print("No matching doc. Connecting you to a support engineer.")
    else:
        prompt = "Document: " + best_chunk + "\nQuestion: " + question
        response = client.messages.create(
            model=MODEL,
            max_tokens=200,
            system=SYSTEM_PROMPT,
            messages=[{"role": "user", "content": prompt}],
        )
        for block in response.content:
            if block.type == "text":
                print("Answer:", block.text)
    print("-" * 40)