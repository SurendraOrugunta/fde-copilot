import chromadb
from dotenv import load_dotenv
from anthropic import Anthropic
from sentence_transformers import SentenceTransformer

load_dotenv()
client = Anthropic()
MODEL = "claude-haiku-5-5"
embedder = SentenceTransformer("all-MiniLM-L6-v2")
THRESHOLD = 0.30

SYSTEM_PROMPT = (
    "You are a Testsigma support assistant. "
    "Answer ONLY using the document given. "
    "If the document does not answer the question, reply exactly: I don't know. "
    "Speak directly to the customer. Don't mention the document. "
    "Answer in 1 or 2 short sentences, max 20 words."
)

db = chromadb.PersistentClient(path="chroma_db")
collection = db.get_collection(name="help_docs")      # open the existing collection

questions = [
    "how do I reset my password",
    "my locator cannot find the button",
    "how do I export a report to PDF",
]

for question in questions:
    print("Question:", question)
    question_vector = embedder.encode(question)

    results = collection.query(
        query_embeddings=[question_vector],              # 1: the question's numbers, as a list
        n_results=1,                          # give me the 1 closest chunk
    )

    best_chunk = results["documents"][0][0]
    distance = results["distances"][0][0]
    best_score = 1 - distance                     # 2: ChromaDB gives "distance"; similarity = 1 - distance
    print("Score:", round(best_score, 2))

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