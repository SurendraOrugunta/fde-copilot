import sqlite3
from agent_triage import run_agent, DB_PATH

test_cases = [
    {"ticket_id": "T-105", "message": "Nobody in our company can open the app since 9 AM. Production is down.", "expected": "P1"},
    {"ticket_id": "T-106", "message": "How do I run tests in parallel?", "expected": "P3"},
    {"ticket_id": "T-107", "message": "Element not found errors on the checkout page, but tests pass on retry.", "expected": "P2"},
    {"ticket_id": "T-109", "message": "Users get a 401 error when calling the API since this morning.", "expected": "NOT SAVED"},
]

# ---- setup: remove old test rows, so every run starts clean ----
conn = sqlite3.connect(DB_PATH)
for case in test_cases:
    conn.execute("DELETE FROM triaged_tickets WHERE ticket_id = ?", (case["ticket_id"],))
conn.commit()
conn.close()

# ---- run the agent on each ticket, then check the database ----
passed = 0
for case in test_cases:
    print("=" * 60)
    run_agent("New ticket " + case["ticket_id"] + ": " + case["message"])

    conn = sqlite3.connect(DB_PATH)
    row = conn.execute(
        "SELECT priority FROM triaged_tickets WHERE ticket_id = ?", (case["ticket_id"],)
    ).fetchone()
    conn.close()

    if row is None:
        actual = "NOT SAVED"
    else:
        actual = row[0]

    if actual == case["expected"]:
        print("PASS:", case["ticket_id"], "expected", case["expected"], "got", actual)
        passed = passed + 1
    else:
        print("FAIL:", case["ticket_id"], "expected", case["expected"], "got", actual)

print("=" * 60)
print("Score:", passed, "/", len(test_cases))                        # 3: the total number of test cases