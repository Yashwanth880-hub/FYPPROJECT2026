# make_fixed_loops_10k.py
import json
import random

OUT = "fixed_loops_10k.jsonl"
SAMPLES = 10000

def make_for_loop():
    i = random.choice(["i","j","k","idx"])
    start = random.randint(0,3)
    end = random.randint(3,15)
    body = random.choice([
        f"System.out.println({i});",
        f"sum += {i};",
        f"{i}++;"
    ])
    java = (
        f"for (int {i} = {start}; {i} < {end}; {i}++) {{ "
        f"{body} }}"
    )

    # Python translation (correct)
    py_body = ""
    if "println" in body:
        py_body = f"print({i})"
    elif "sum" in body:
        py_body = f"sum += {i}"
    else:
        py_body = f"{i} += 1"

    py = (
        f"for {i} in range({start}, {end}):\n"
        f"    {py_body}"
    )

    return java, py


with open(OUT, "w") as f:
    for _ in range(SAMPLES):
        java, py = make_for_loop()
        item = {
            "source": "translate java to python: " + java,
            "target": py
        }
        f.write(json.dumps(item) + "\n")

print(f"Generated {SAMPLES} fixed-loop samples → {OUT}")
