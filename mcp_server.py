from pathlib import Path
import sqlite3
import chromadb
from mcp.server import MCPServer
from sentence_transformers import SentenceTransformer

BASE_DIR = Path(__file__).parent                # 1: the FOLDER that contains this file
DB_PATH = BASE_DIR / "fde.db"
CHROMA_PATH = BASE_DIR / "chroma_db"

embedder = SentenceTransformer("all-MiniLM-L6-v2")
collection = chromadb.PersistentClient(path=str(CHROMA_PATH)).get_collection(name="help_docs")
THRESHOLD = 0.30
mcp = MCPServer("fde-copilot")                  # the server's name

@mcp.tool()                                     # this line turns the function into an MCP tool
def get_ticket_details(ticket_id: str) -> dict:
    """Get the priority, category and summary of a support ticket by its ID, for example T-101."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.execute(
        "SELECT ticket_id, priority, category, summary FROM triaged_tickets WHERE ticket_id = ?",
        (ticket_id,),
    )
    row = cursor.fetchone()
    conn.close()
    if row is None:
        return {"error": "Ticket " + ticket_id + " not found"}
    return {"ticket_id": row[0], "priority": row[1], "category": row[2], "summary": row[3]}      

@mcp.tool()                                          # 1: make it an MCP tool
def search_help_docs(query: str) -> dict:           # 2: the type hint for text
    """Search the help documentation for how-to and troubleshooting answers."""
    vector = embedder.encode(query)
    results = collection.query(query_embeddings=[vector.tolist()], n_results=1)
    score = 1 - results["distances"][0][0]
    if score < THRESHOLD:
        return {"result": "No matching help article found"}
    return {"article": results["documents"][0][0], "score": round(score, 2)}               

if __name__== "__main__":
    mcp.run()                                   # 2: start the server