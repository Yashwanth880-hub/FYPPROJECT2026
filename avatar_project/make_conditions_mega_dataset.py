# make_conditions_mega_dataset.py
import json
import random

OUT = "conditions_mega_25k.jsonl"
SAMPLES = 25000

VARS = ["a", "b", "c", "x", "y", "z", "value", "num"]
OPS = [">", "<", ">=", "<=", "==", "!="]
LOGIC = ["&&", "||"]
PRINTS = [
    'System.out.println("OK");',
    'System.out.println("YES");',
    'System.out.println("NO");',
    'System.out.println(value);',
    'System.out.println(x);'
]

def rand_var():
    return random.choice(VARS)

def rand_op():
    return random.choice(OPS)

def rand_logic():
    return random.choice(LOGIC)

def rand_val():
    return random.choice(VARS + [str(random.randint(0, 20))])

def make_simple_if():
    v1, op, v2 = rand_var(), rand_op(), rand_val()
    body = random.choice(PRINTS)
    return f"if ({v1} {op} {v2}) {{ {body} }}"

def make_if_else():
    v1, op, v2 = rand_var(), rand_op(), rand_val()
    body1 = random.choice(PRINTS)
    body2 = random.choice(PRINTS)
    return f"if ({v1} {op} {v2}) {{ {body1} }} else {{ {body2} }}"

def make_else_if():
    v1, op1, v2 = rand_var(), rand_op(), rand_val()
    v3, op2, v4 = rand_var(), rand_op(), rand_val()
    b1 = random.choice(PRINTS)
    b2 = random.choice(PRINTS)
    b3 = random.choice(PRINTS)
    return (
        f"if ({v1} {op1} {v2}) {{ {b1} }} "
        f"else if ({v3} {op2} {v4}) {{ {b2} }} "
        f"else {{ {b3} }}"
    )

def make_logical_if():
    v1, v2 = rand_var(), rand_var()
    op = rand_logic()
    body = random.choice(PRINTS)
    return f"if ({v1} {op} {v2}) {{ {body} }}"

def make_nested_if():
    v1, op1, v2 = rand_var(), rand_op(), rand_val()
    v3, op2, v4 = rand_var(), rand_op(), rand_val()
    b1 = random.choice(PRINTS)
    b2 = random.choice(PRINTS)
    return (
        f"if ({v1} {op1} {v2}) {{ "
        f"if ({v3} {op2} {v4}) {{ {b1} }} else {{ {b2} }} }}"
    )

# ----------------------------------
# Convert Java → Python
# ----------------------------------

def conv_print(java_body):
    if "println" in java_body:
        v = java_body.replace("System.out.println", "").strip("(); ")
        if v.startswith('"'):
            return f'print({v})'
        return f'print({v})'
    return java_body.replace(";", "")

def conv_condition(cond):
    cond = cond.replace("&&", "and").replace("||", "or")
    return cond

def convert_if(java):
    """Convert entire if/else chain."""
    parts = java.split("}")
    py_lines = []

    for block in parts:
        block = block.strip()
        if block == "":
            continue

        if block.startswith("if"):
            cond = block[block.find("(")+1 : block.find(")")]
            cond = conv_condition(cond)
            body = block[block.find("{")+1:].strip()
            body_py = conv_print(body)
            py_lines.append(f"if {cond}:")
            py_lines.append(f"    {body_py}")

        elif block.startswith("else if"):
            cond = block[block.find("(")+1 : block.find(")")]
            cond = conv_condition(cond)
            body = block[block.find("{")+1:].strip()
            body_py = conv_print(body)
            py_lines.append(f"elif {cond}:")
            py_lines.append(f"    {body_py}")

        elif block.startswith("else"):
            body = block[block.find("{")+1:].strip()
            body_py = conv_print(body)
            py_lines.append("else:")
            py_lines.append(f"    {body_py}")

    return "\n".join(py_lines)

# ----------------------------------
# Generate Dataset
# ----------------------------------

with open(OUT, "w") as f:
    for _ in range(SAMPLES):
        choice = random.randint(1, 5)

        if choice == 1:
            java = make_simple_if()
        elif choice == 2:
            java = make_if_else()
        elif choice == 3:
            java = make_else_if()
        elif choice == 4:
            java = make_logical_if()
        else:
            java = make_nested_if()

        py = convert_if(java)
        item = {
            "source": "translate java to python: " + java,
            "target": py
        }
        f.write(json.dumps(item) + "\n")

print(f"Generated {SAMPLES} condition samples → {OUT}")
