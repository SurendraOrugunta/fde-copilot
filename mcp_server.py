import sqlite3
from mcp.server import MCPServer

mcp = MCPServer("fde-copilot")                  # the server's name

@mcp.tool()                                     # this line turns the function into an MCP tool
def get_ticket_details(ticket_id: str) -> dict:
    """Get the priority, category and summary of a support ticket by its ID, for example T-101."""
    conn = sqlite3.connect("fde.db")
    cursor = conn.execute(
        "SELECT ticket_id, priority, category, summary FROM triaged_tickets WHERE ticket_id = ?",
        (ticket_id,),
    )
    row = cursor.fetchone()
    conn.close()
    if row is None:
        return {"error": "Ticket " + ticket_id + " not found"}
    return {"ticket_id": row[0], "priority": row[1], "category": row[2], "summary": row[3]}                     

if __name__== "__main__":
    mcp.run()                                   # 2: start the server