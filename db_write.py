import sqlite3

conn = sqlite3.connect("practice.db")

conn.execute(
    "INSERT INTO tickets (priority, category, summary) VALUES (?,?,?)",    # 1. placeholders
    ("P2", "export", "Excel export is slow"),
)

conn.commit()           # 2. SAVE the change
conn.close()           # 3. close
print("Ticket saved!")