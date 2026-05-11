import json
import random

OUTFILE = "advanced_java_python_50k.jsonl"

samples = []

# ------------------------------------------------------------
# A1 — FOR LOOPS
# ------------------------------------------------------------
for _ in range(10000):
    var = random.choice(["i", "j", "k", "idx"])
    start = random.choice([0, 1, random.randint(0, 5)])
    end = random.choice(["n", "m", "len", random.randint(5, 20)])

    java = f"for (int {var} = {start}; {var} < {end}; {var}++)"
    python = f"for {var} in range({start}, {end}):"

    samples.append({"source": java, "target": python})

    # <= version
    java2 = f"for (int {var} = {start}; {var} <= {end}; {var}++)"
    python2 = f"for {var} in range({start}, {end}+1):"

    samples.append({"source": java2, "target": python2})


# ------------------------------------------------------------
# A2 — ARRAYS
# ------------------------------------------------------------
for _ in range(10000):
    arr = random.choice(["arr", "nums", "data", "values"])
    size = random.choice(["n", "m", random.randint(5, 30)])

    java = f"int[] {arr} = new int[{size}];"
    python = f"{arr} = [0] * {size}"

    samples.append({"source": java, "target": python})

    # With initialization
    val = random.randint(1, 9)
    java2 = f"int[] {arr} = {{ {val}, {val+1}, {val+2} }};"
    python2 = f"{arr} = [ {val}, {val+1}, {val+2} ]"

    samples.append({"source": java2, "target": python2})


# ------------------------------------------------------------
# A3 — IF/ELSE
# ------------------------------------------------------------
conditions = ["x > 10", "a == b", "count != 0", "value <= limit", "n % 2 == 0"]

for cond in conditions:
    for _ in range(1500):
        body = random.choice(["y = y + 1;", "sum += x;", "return true;", "cnt++;"])
        body_py = body.replace(";", "").replace("++", " += 1")

        java = f"if ({cond}) {{ {body} }}"
        python = f"if {cond}:\n    {body_py}"

        samples.append({"source": java, "target": python})

        # else case
        java2 = f"if ({cond}) {{ {body} }} else {{ {body} }}"
        python2 = f"if {cond}:\n    {body_py}\nelse:\n    {body_py}"

        samples.append({"source": java2, "target": python2})


# ------------------------------------------------------------
# A4 — FUNCTION DEFINITIONS
# ------------------------------------------------------------
for _ in range(8000):
    func = random.choice(["add", "sum", "compute", "calc", "solve"])
    arg1 = random.choice(["a", "x", "num1"])
    arg2 = random.choice(["b", "y", "num2"])

    java = f"public int {func}(int {arg1}, int {arg2}) {{ return {arg1} + {arg2}; }}"
    python = f"def {func}({arg1}, {arg2}):\n    return {arg1} + {arg2}"

    samples.append({"source": java, "target": python})


# ------------------------------------------------------------
# A5 — CLASS DEFINITIONS
# ------------------------------------------------------------
for _ in range(6000):
    cname = random.choice(["Person", "Node", "Car", "Student"])
    field = random.choice(["age", "value", "speed", "marks"])

    java = f"class {cname} {{ int {field}; }}"
    python = f"class {cname}:\n    def __init__(self):\n        self.{field} = None"

    samples.append({"source": java, "target": python})


# ------------------------------------------------------------
# WRITE TO FILE
# ------------------------------------------------------------
with open(OUTFILE, "w") as f:
    for s in samples:
        json.dump(s, f)
        f.write("\n")

print(f"Generated {len(samples)} samples → {OUTFILE}")
