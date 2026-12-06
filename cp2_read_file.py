import json,os, tempfile
from common import client, MODEL

def read_file(path : str)-> str:
    try:
        with open(path , encoding="utf-8") as f:
            return f.read()
    except Exception as e:
        return f"Error : {e}"

SCHEMA=[{
    "type": "function",
    "function":{
        "name" : "read_file",
        "description":"Read a file and return its contents",
        "parameters": {
            "type" : "objects",
            "properties": {"path" : {"type" : "string"}},
            "required" : ["path"],
        },
    },
}]

# a file only you know the contents of , so the model cant guess 

secret_path=os.path.join(tempfile.mkdtemp() , "note.txt")
with open(secret_path , "w") as f:
    f.write("The launch code is PINEAPPLE-42.")

messages = [{"role": "user", "content": f"What does {secret_path} say?"}]


r1 = client.chat.completions.create(model=MODEL, messages=messages, tools=SCHEMA)
msg = r1.choices[0].message
print("finish_reason:", r1.choices[0].finish_reason)
print("tool_calls:", msg.tool_calls)
assert msg.tool_calls, "model did not call the tool. Does this model support tools?"

messages.append(msg.model_dump(exclude_none=True))


for tc in msg.tool_calls:
    args = json.loads(tc.function.arguments)
    messages.append({
        "role": "tool",
        "tool_call_id": tc.id,
        "content": read_file(**args),
    })


r2 = client.chat.completions.create(model=MODEL, messages=messages, tools=SCHEMA)
answer = r2.choices[0].message.content
print(answer)
assert "PINEAPPLE-42" in answer
print("PASS")
