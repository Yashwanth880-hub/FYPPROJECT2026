# make_loops_mega_dataset.py
import json
import random

OUT = "loops_mega_30k.jsonl"
SAMPLES = 30000

VARS = ["i", "j", "k", "x", "y", "index", "count"]
LIMITS = ["5", "10", "20", "n", "m", "arr.length", "size"]
STEPS = ["i++", "i--", "i+=2", "i-=2"]
COND_PARTS = ["<", "<=", ">", ">="]

def rand_var():
    return random.choice(VARS)

def rand_limit():
    return random.choice(LIMITS)

def rand_step(var):
    s = random.choice(STEPS)
    return s.replace("i", var)

def rand_cond(var):
    op = random.choice(COND_PARTS)
    return f"{var} {op} {rand_limit()}"

def java_for_loop():
    """Generate multiple for-loop patterns."""
    v = rand_var()
    start = random.randint(0, 5)
    cond = rand_cond(v)
    step = rand_step(v)

    body_type = random.randint(1, 4)

    if body_type == 1:
        body = f"System.out.println({v});"
    elif body_type == 2:
        body = f"{v} = {v} + 1;"
    elif body_type == 3:
        body = f"sum += {v};"
    else:
        body = ""

    return f"for (int {v} = {start}; {cond}; {step}) {{ {body} }}"

def java_while_loop():
    v = rand_var()
    cond = rand_cond(v)
    body = random.choice([
        f"System.out.println({v});",
        f"{v}++;",
        f"{v}--;",
        f"sum += {v};",
        ""
    ])
    return f"while ({cond}) {{ {body} }}"

def python_for(j):
    """Convert Java for-loop to Python."""
    # extract inside parentheses
    inside = j[j.find("(")+1 : j.find(")")]
    init, cond, step = [x.strip() for x in inside.split(";")]

    v = init.split()[1] if "int" in init else init.split("=")[0].strip()
    start = init.split("=")[1].strip()

    # determine direction
    if "++" in step:
        step_py = 1
    elif "--" in step:
        step_py = -1
    elif "+=" in step:
        step_py = int(step.split("+=")[1])
    elif "-=" in step:
        step_py = -int(step.split("-=")[1])
    else:
        step_py = 1

    # extract limit
    cond_mid = cond.split()
    limit = cond_mid[2]

    # range logic
    if step_py == 1:
        py = f"for {v} in range({start}, {limit}):"
    elif step_py == -1:
        py = f"for {v} in range({start}, {limit}, -1):"
    else:
        py = f"for {v} in range({start}, {limit}, {step_py}):"

    # body
    inner = j[j.find('{')+1 : j.rfind('}')].strip()
    if inner == "":
        body = "    pass"
    else:
        if "println" in inner:
            val = inner.replace("System.out.println", "").strip("(); ")
            body = f"    print({val})"
        else:
            body = "    " + inner.replace(";", "")

    return py + "\n" + body

def python_while(j):
    """Convert Java while-loop to Python."""
    cond = j[j.find("(")+1 : j.find(")")]
    body = j[j.find('{')+1 : j.rfind('}')].strip()

    py = f"while {cond}:"

    if body == "":
        body_py = "    pass"
    elif "println" in body:
        val = body.replace("System.out.println", "").strip("(); ")
        body_py = f"    print({val})"
    else:
        body_py = "    " + body.replace(";", "")

    return py + "\n" + body_py

def convert(java_code):
    if java_code.startswith("for"):
        return python_for(java_code)
    if java_code.startswith("while"):
        return python_while(java_code)
    return "print('unknown')"

# ------------------------------------
# Generate dataset
# ------------------------------------
with open(OUT, "w") as f:
    for _ in range(SAMPLES):
        if random.random() < 0.5:
            java = java_for_loop()
        else:
            java = java_while_loop()

        py = convert(java)
        f.write(json.dumps({"source": "translate java to python: " + java, "target": py}) + "\n")

print(f"Generated {SAMPLES} loop samples → {OUT}")
