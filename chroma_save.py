import chromadb
from sentence_transformers import SentenceTransformer

embedder = SentenceTransformer("all-MiniLM-L6-v2")

with open("help_doc.txt") as f:
    chunks = f.read().split("\n\n")

chunk_vectors = embedder.encode(chunks)

db = chromadb.PersistentClient(path="chroma_db")     # saves to a folder on disk
collection = db.get_or_create_collection(            # a "collection" = like a table
    name="help_docs",
    metadata={"hnsw:space": "cosine"},              # compare by meaning (cosine similarity)
)

ids = []
for i in range(len(chunks)):
    ids.append("chunk-" + str(i))                   # chunk-0, chunk-1, ...

collection.upsert(                                  # upsert = insert, or update if the ID exists
    ids=ids,                                         # 1
    documents=chunks,
    embeddings=chunk_vectors.tolist(),
)

print("Saved chunks:", collection.count())