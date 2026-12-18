import chromadb
from sentence_transformers import SentenceTransformer

embedder = SentenceTransformer("all-MiniLM-L6-v2")
db = chromadb.PersistentClient(path="chroma_db")
collection = db.get_collection(name="help_docs")
THRESHOLD = 0.35

# Test cases: question + expected chunk ID (None = should escalate)
test_cases = [
    {"question": "how do I reset my password",               "expected": "chunk-4"},
    {"question": "I forgot my password",                      "expected": "chunk-4"},
    {"question": "my locator cannot find the button",         "expected": "chunk-3"},
    {"question": "element not found error",                   "expected": "chunk-3"},
    {"question": "my API key stopped working",                "expected": "chunk-0"},
    {"question": "I get error 401",                           "expected": "chunk-0"},
    {"question": "too many requests error",                   "expected": "chunk-1"},
    {"question": "my test step takes too long and fails",     "expected": "chunk-2"},
    {"question": "how can I run many tests at the same time", "expected": "chunk-5"},
    {"question": "how do I export a report to PDF",           "expected": None},
    {"question": "what is the price of the enterprise plan",  "expected": None},
    {"question": "can I integrate with Jira",                 "expected": None},
]

passed = 0

# 1) Search once per question, and save the results
rows = []
for case in test_cases:
    question_vector = embedder.encode(case["question"])
    results = collection.query(query_embeddings=[question_vector.tolist()], n_results=1)
    rows.append({
        "expected": case["expected"],
        "best_id": results["ids"][0][0],
        "score": 1 - results["distances"][0][0],
    })

# 2) Try many thresholds on the same results
for threshold in [0.2, 0.25, 0.3, 0.35, 0.4, 0.45, 0.5]:
    passed = 0
    for row in rows:
        if row["score"] < threshold:               # 1: compare with the threshold we're testing now
            actual = None
        else:
            actual = row["best_id"]
        if actual == row["expected"]:              # 2
            passed = passed + 1
    print("Threshold", threshold, "->", passed, "/", len(rows))