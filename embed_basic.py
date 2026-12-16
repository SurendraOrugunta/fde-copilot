from sentence_transformers import SentenceTransformer

model = SentenceTransformer("all-MiniLM-L6-v2")   # first run downloads the model (~90 MB)

sentences = [
    "my locator cannot find the button",                                        # the question
    "Element not found: Use a more stable locator, like an ID, instead of XPath.",
    "Error 401: The API key is invalid or expired.",
]

vectors = model.encode(sentences)                 # sentences → numbers

print("Numbers per sentence:", len(vectors[0]))
print("First 5 numbers:", vectors[0][:5])

scores = model.similarity(vectors[0], vectors[1:])   # question vs each doc
print("Similarity scores:", scores)