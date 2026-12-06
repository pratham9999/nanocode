import json,os,re,tempfile
from common import client,MODEL

def read_file(path : str)->str:
    try:
        with open(path , encoding="utf-8") as f:
            return f.read()
    except Exception as e:
        return f"Error : {e}"


def grep(pattern: str, path: str = ".") -> str:
    regex = re.compile(pattern)
    hits = []
    for dp, _, files in os.walk(path):
        for fn in files:
            fp = os.path.join(dp, fn)
            try:
                with open(fp, encoding="utf-8") as f:
                    for n, line in enumerate(f, 1):
                        if regex.search(line):
                            hits.append(f"{fp}:{n}: {line.rstrip()}")
            except (UnicodeDecodeError, OSError):
                continue
    return "\n".join(hits) or "No matches found."


FUNCS = {"read_file": read_file, "grep": grep}
SCHEMAS = [
    {"type": "function", "function": {
        "name": "read_file", "description": "Read a file.",
        "parameters": {"type": "object",
                       "properties": {"path": {"type": "string"}},
                       "required": ["path"]}}},
    {"type": "function", "function": {
        "name": "grep", "description": "Regex search under a directory.",
        "parameters": {"type": "object",
                       "properties": {"pattern": {"type": "string"},
                                      "path": {"type": "string"}},
                       "required": ["pattern"]}}},
]


def agent(messages, max_iter=10):
    for i in range(max_iter):
        r = client.chat.completions.create(model=MODEL, messages=messages, tools=SCHEMAS)
        msg = r.choices[0].message
        messages.append(msg.model_dump(exclude_none=True))
        if not msg.tool_calls:                      # <- is this the best stop condition?
            return msg.content, i + 1
        for tc in msg.tool_calls:
            try:
                args = json.loads(tc.function.arguments)
                out = FUNCS[tc.function.name](**args)
            except Exception as e:
                out = f"Error: {e}"
            messages.append({"role": "tool", "tool_call_id": tc.id, "content": out})
    return "STOPPED: max_iter reached", max_iter


if __name__ == "__main__":
    d = tempfile.mkdtemp()
    for name, body in {
        "a.py": "def hello():\n    return 1\n",
        "b.py": "def magic_number():\n    return 7\n",
        "c.py": "import b\nprint(b.magic_number())\n",
    }.items():
        with open(os.path.join(d, name), "w") as f:
            f.write(body)
 
    msgs = [{"role": "user",
             "content": f"In the directory {d}, which file defines magic_number and what does it return?"}]
    answer, iters = agent(msgs)
    print(answer, f"\n(iterations used: {iters})")
    assert "b.py" in answer and "7" in answer
    print("PASS")
 

