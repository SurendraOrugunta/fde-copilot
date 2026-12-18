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
collection = db.get_collection(name="help_docs")

# must_include = a key phrase the answer must contain (None = should escalate)
test_cases = [
    {"question": "how do I reset my password",            "must_include": "forgot password"},
    {"question": "my API key stopped working",            "must_include": "api keys"},
    {"question": "too many requests error",               "must_include": "60 seconds"},
    {"question": "my test step takes too long and fails", "must_include": "timeout"},
    {"question": "how do I export a report to PDF",       "must_include": None},
    {"question": "can I integrate with Jira",             "must_include": None},
]

passed = 0

for case in test_cases:
    question = case["question"]
    question_vector = embedder.encode(question)
    results = collection.query(query_embeddings=[question_vector.tolist()], n_results=1)
    score = 1 - results["distances"][0][0]
    best_chunk = results["documents"][0][0]

    if score < THRESHOLD:
        answer = None                                  # 1: escalated → no answer
    else:
        prompt = "Document: " + best_chunk + "\nQuestion: " + question
        response = client.messages.create(
            model=MODEL,
            max_tokens=200,
            system=SYSTEM_PROMPT,
            messages=[{"role": "user", "content": prompt}],
        )
        answer = ""
        for block in response.content:
            if block.type == "text":
                answer = answer + block.text

    # ---- checks (soft assertions) ----
    problems = []
    if case["must_include"] is None:                  # should escalate
        if answer is not None:
            problems.append("should escalate, but answered")
    else:                                             # should answer
        if answer is None:
            problems.append("escalated, but should answer")
        else:
            if case["must_include"] not in answer.lower():
                problems.append("missing: " + case["must_include"])
            if len(answer.split()) > 30:             # 2: the word limit
                problems.append("too long: " + str(len(answer.split())) + " words")
            if "document" in answer.lower():
                problems.append("mentions 'document'")

    if len(problems) == 0:                          # 3: no problems = PASS
        passed = passed + 1
        print("PASS |", question)
    else:
        print("FAIL |", question, "|", problems)
    print("     Answer:", answer)

print("Score:", passed, "/", len(test_cases))