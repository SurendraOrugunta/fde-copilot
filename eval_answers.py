from dotenv import load_dotenv
from anthropic import Anthropic

from help_search import search_help_docs

load_dotenv()
client = Anthropic()
MODEL = "claude-haiku-5-5"

SYSTEM_PROMPT = (
    "You are a Testsigma support assistant. "
    "Answer ONLY using the document given. "
    "If the document does not answer the question, reply exactly: I don't know. "
    "Speak directly to the customer. Don't mention the document. "
    "Answer in 1 or 2 short sentences, max 20 words."
)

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
    found = search_help_docs(question)

    if "articles" not in found:
        answer = None                                  # escalated, no answer
    else:
        text = ""
        for item in found["articles"]:
            text = text + item["article"] + "\n\n"
        prompt = "Document: " + text + "Question: " + question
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