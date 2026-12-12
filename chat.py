from dotenv import load_dotenv
from anthropic import Anthropic

load_dotenv()
client = Anthropic()

MODEL = "claude-haiku-5-5"
SYSTEM_PROMPT = "You are a friendly support assistant. Answer in max 2 short sentences."

messages = []                                   # 1. empty list

while True:
    user_input = input("You: ")                    # 2. ask the user
    if user_input == "exit":
        break                                      # 3. stop the loop

    messages.append({"role": "user", "content": user_input})       # 4. add to history

    response = client.messages.create(
        model=MODEL,
        max_tokens=500,
        system=SYSTEM_PROMPT,
        messages=messages,                            # 5. send the WHOLE history
    )

    reply = ""
    for block in response.content:
        if block.type == "text":
            reply = reply + block.text

    print("Claude:", reply)
    messages.append({"role": "assistant", "content": reply})            # 6. add Claude's answer
    print("(tokens in:", response.usage.input_tokens, ")")