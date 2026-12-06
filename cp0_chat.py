"""Stage 0 checkpoint: one streamed reply.  Run: python cp0_chat.py"""
from common import client, MODEL

stream = client.chat.completions.create(
    model=MODEL,
    messages=[{"role": "user", "content": "Say hello in one sentence."}],
    stream=True,
)
for chunk in stream:
    # Some providers send chunks with an empty `choices` list (e.g. usage info).
    if chunk.choices and chunk.choices[0].delta.content:
        print(chunk.choices[0].delta.content, end="", flush=True)
print()