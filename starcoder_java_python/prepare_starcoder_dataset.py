# prepare_starcoder_dataset.py
import json

SRC_TRAIN = "/home/srinu/avatar_project/train_prefix.jsonl"
SRC_VALID = "/home/srinu/avatar_project/valid_prefix.jsonl"

OUT_TRAIN = "train_starcoder.jsonl"
OUT_VALID = "valid_starcoder.jsonl"

PROMPT_TEMPLATE = """### Task:
Translate the following Java code to Python.

### Java:
{java}

### Python:
{python}
"""

def convert(inp, out):
    count = 0
    with open(inp) as f, open(out, "w") as w:
        for line in f:
            obj = json.loads(line)

            java = obj["source"].strip()
            python = obj["target"].strip()

            text = PROMPT_TEMPLATE.format(java=java, python=python)

            w.write(json.dumps({"text": text}) + "\n")
            count += 1

    print(f"Written {count} samples to {out}")

if __name__ == "__main__":
    convert(SRC_TRAIN, OUT_TRAIN)
    convert(SRC_VALID, OUT_VALID)
