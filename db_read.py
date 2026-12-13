import sqlite3
conn = sqlite3.connect('practice.db')
cursor = conn.execute('SELECT * FROM tickets')
rows = cursor.fetchall()

for row in rows:
    print("Ticket", row[0], "| priority:", row[1], "| category:", row[2], "| summary:", row[3])
conn.close()