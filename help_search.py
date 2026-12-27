from pathlib import Path

import chromadb
from sentence_transformers import SentenceTransformer

CHROMA_PATH = Path(__file__).parent / "chroma_db"
THRESHOLD = 0.30
MAX_ARTICLES = 3

embedder = SentenceTransformer("all-MiniLM-L6-v2")
client = chromadb.PersistentClient(path=str(CHROMA_PATH))
collection = client.get_or_create_collection(name="help_docs", metadata={"hnsw:space": "cosine"})

if collection.count() == 0:
    chunks = (Path(__file__).parent / "help_doc.txt").read_text().split("\n\n")
    ids = []
    for i in range(len(chunks)):
        ids.append("chunk-" + str(i))
    collection.upsert(ids=ids, documents=chunks, embeddings=embedder.encode(chunks).tolist())


def search_help_docs(query):
    vector = embedder.encode(query)
    results = collection.query(query_embeddings=[vector.tolist()], n_results=MAX_ARTICLES)   # use the constant, not 3

    articles = []
    for i in range(len(results["documents"][0])):
        score = 1 - results["distances"][0][i]
        if score >= THRESHOLD:
            articles.append({"article": results["documents"][0][i], "score": round(score, 2)})

    if len(articles) == 0:
        return {"result": "No matching help article found"}
    return {"articles": articles}