from common import client, MODEL

messages = [{"role": "system", "content": "You are a concise assistant."}]

def chat(user_text: str) -> str:
    messages.append({"role": "user", "content": user_text})
    r = client.chat.completions.create(model=MODEL, messages=messages)
    reply = r.choices[0].message.content or ""
    messages.append({"role": "assistant", "content": reply})
    return reply

if __name__ == "__main__":
    chat("My name is PK. Just acknowledge.")
    answer = chat("What is my name?")
    print(answer)
    assert "PK" in answer, "history was not sent correctly"
    print("PASS, messages sent on last call:", len(messages) - 1)