# make_println_mega_dataset.py
import json
import random

OUT = "println_mega_50k.jsonl"
SAMPLES = 50000

STRINGS = [
    "Hello", "Hi", "Welcome", "Done", "Finished", "OK", "Success",
    "Error", "Value", "Result", "Test", "Output", "Checking"
]

VARIABLES = ["x", "y", "z", "n", "i", "j", "sum", "count", "res"]

EXPRESSIONS = [
    "x + 1", "n * 2", "i - 3", "count / 2", "sum % 5",
    "x * y", "i + j", "n - 10", "x * x", "i * i + j"
]

def random_string():
    return '"' + random.choice(STRINGS) + '"'

def random_var():
    return random.choice(VARIABLES)

def random_expr():
    return random.choice(EXPRESSIONS)

def random_concat():
    return f"{random_string()} + {random_string()}"

def java_print():
    """Generate random java println patterns."""
    choice = random.randint(1, 6)

    if choice == 1:
        return f'System.out.println({random_string()});'
    elif choice == 2:
        return f'System.out.println({random_var()});'
    elif choice == 3:
        return f'System.out.println({random_expr()});'
    elif choice == 4:
        return f'System.out.println({random_concat()});'
    elif choice == 5:
        # messy spacing
        return f'System . out . println ( {random_string()} ) ;'
    else:
        # inside fake block
        return f'if(x>0) System.out.println({random_string()});'

def python_print(java_code):
    """Get Python equivalent."""
    # extract inside println(...)
    inner = java_code
    inner = inner.replace("System", "")
    inner = inner.replace("out", "")
    inner = inner.replace("println", "")
    inner = inner.replace("(", "")
    inner = inner.replace(")", "")
    inner = inner.replace(";", "")
    inner = inner.replace(".", "")
    inner = inner.strip()

    # fix patterns like 'if x>0 print "Hello"'
    if java_code.startswith("if"):
        cond = "x > 0"
        return f"if {cond}:\n    print({inner})"

    return f"print({inner})"

# Generate dataset
with open(OUT, "w") as f:
    for _ in range(SAMPLES):
        java = java_print()
        py = python_print(java)
        f.write(json.dumps({"source": "translate java to python: " + java, "target": py}) + "\n")

print(f"Generated {SAMPLES} println training samples → {OUT}")
