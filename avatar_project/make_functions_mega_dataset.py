# make_functions_mega_dataset.py
import json
import random

OUT = "functions_mega_20k.jsonl"
SAMPLES = 20000

VARS = ["a", "b", "c", "x", "y", "z", "n", "value"]
OPS = ["+", "-", "*", "/", "%"]

PRINTS = [
    'System.out.println(a);',
    'System.out.println(b);',
    'System.out.println(x);',
    'System.out.println("OK");',
    'System.out.println("DONE");'
]


def rand_var(): return random.choice(VARS)
def rand_val(): return random.choice(VARS + [str(random.randint(1, 20))])
def rand_op(): return random.choice(OPS)


# ----------------------------------------------------
#  JAVA FUNCTION GENERATORS
# ----------------------------------------------------

def make_simple_function():
    name = "func" + str(random.randint(1, 9999))
    v = rand_var()
    return f"int {name}(int {v}) {{ return {v}; }}"


def make_two_arg_function():
    name = "calc" + str(random.randint(1, 9999))
    a, b = rand_var(), rand_var()
    op = rand_op()
    return f"int {name}(int {a}, int {b}) {{ return {a} {op} {b}; }}"


def make_void_function():
    name = "show" + str(random.randint(1, 9999))
    v = rand_var()
    p = random.choice(PRINTS)
    return f"void {name}(int {v}) {{ {p} }}"


def make_function_with_loop():
    name = "sumLoop" + str(random.randint(1, 9999))
    n = rand_var()
    return (
        f"int {name}(int {n}) {{ "
        f"int total = 0; "
        f"for (int i = 0; i < {n}; i++) {{ total += i; }} "
        f"return total; }}"
    )


def make_function_with_condition():
    name = "check" + str(random.randint(1, 9999))
    v = rand_var()
    return (
        f"int {name}(int {v}) {{ "
        f"if ({v} > 10) {{ return {v}; }} else {{ return {v} - 1; }} }}"
    )


# ----------------------------------------------------
#  SAFE JAVA → PYTHON CONVERTER
# ----------------------------------------------------

def convert_java_function(java):
    java = java.replace("{", "{ ").replace("}", " }")
    parts = java.split("{")

    signature = parts[0].strip()
    body = parts[1].replace("}", "").strip()

    # -------- Parse signature --------
    tokens = signature.replace("(", " ").replace(")", " ").split()
    return_type = tokens[0]
    name = tokens[1]

    params_raw = signature[signature.find("(")+1 : signature.find(")")]
    params = [p.strip() for p in params_raw.split(",") if p.strip()]
    params_py = [p.split()[-1] for p in params]
    params_py_str = ", ".join(params_py)

    # -------- Convert body --------
    py_lines = []
    stmts = [s.strip() for s in body.split(";") if s.strip()]

    for s in stmts:

        # return
        if s.startswith("return"):
            value = s.replace("return", "").strip()
            py_lines.append(f"    return {value}")
            continue

        # prints
        if "System.out.println" in s:
            val = s.replace("System.out.println", "").strip("(); ")
            py_lines.append(f"    print({val})")
            continue

        # variable declaration
        if s.startswith("int ") and "=" in s:
            left, right = s.replace("int ", "").split("=")
            py_lines.append(f"    {left.strip()} = {right.strip()}")
            continue

        # -------- SAFE LOOP PARSING --------
        if s.startswith("for ("):
            inside = s[s.find("(")+1 : s.find(")")]
            parts = [x.strip() for x in inside.split(";")]

            if len(parts) != 3:
                py_lines.append(f"    # Could not parse loop: {s}")
                continue

            init, cond, step = parts

            if "=" not in init or "<" not in cond:
                py_lines.append(f"    # Invalid loop format: {s}")
                continue

            var = init.split("=")[0].strip()
            start = init.split("=")[1].strip()
            end = cond.split("<")[1].strip()

            py_lines.append(f"    for {var} in range({start}, {end}):")
            continue

        # Fallback for unknown statement
        py_lines.append(f"    # Unparsed: {s}")

    # -------- Build final Python function --------
    python = f"def {name}({params_py_str}):\n" + "\n".join(py_lines)
    return python


# ----------------------------------------------------
#  GENERATE DATASET
# ----------------------------------------------------

with open(OUT, "w") as f:
    for _ in range(SAMPLES):
        choice = random.randint(1, 5)

        if choice == 1:
            java = make_simple_function()
        elif choice == 2:
            java = make_two_arg_function()
        elif choice == 3:
            java = make_void_function()
        elif choice == 4:
            java = make_function_with_loop()
        else:
            java = make_function_with_condition()

        py = convert_java_function(java)

        item = {
            "source": "translate java to python: " + java,
            "target": py
        }
        f.write(json.dumps(item) + "\n")

print(f"Generated {SAMPLES} function samples → {OUT}")
