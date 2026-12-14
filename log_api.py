from dotenv import load_dotenv
from anthropic import Anthropic
from fastapi import FastAPI
from pydantic import BaseModel

load_dotenv()
client = Anthropic()
MODEL = "claude-haiku-5-5"

SYSTEM_PROMPT = (
    "You are a senior support engineer. "
    "For the log error you get, reply in exactly 2 lines: "
    "Meaning: <what went wrong, max 12 words> "
    "Next step: <what to check first, max 12 words>"
)

app = FastAPI()

class LogRequest(BaseModel):     # what the caller must send
    line: str

@app.post("/explain")             # 1: which HTTP method sends data?
def explain(request: LogRequest):
    if "ERROR" not in request.line:          # no error → don't pay for Claude
        return {"line": request.line, "explanation": "No ERROR found in this line."}

    response = client.messages.create(
        model=MODEL,
        max_tokens=200,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": request.line}],   # 2
    )

    text = ""
    for block in response.content:
        if block.type == "text":
            text = text + block.text

    return {"line": request.line, "explanation": text}          # 3