import json
import random

OUT = "print_fix_10k.jsonl"
N = 10000

println_patterns = [
    ('System.out.println("{msg}");', 'print("{msg}")'),
    ('System.out.println({var});', 'print({var})'),
    ('System.out.println({num});', 'print({num})'),
    ('System.out.println();', 'print()'),
]
print_patterns = [
    ('System.out.print("{msg}");', 'print("{msg}", end="")'),
    ('System.out.print({var});', 'print({var}, end="")'),
    ('System.out.print({num});', 'print({num}, end="")'),
]

variables = ["x", "y", "count", "value", "result", "n", "i", "temp"]
messages = [
    "Hello World", "Success", "Done", "Processing", "OK", 
    "Error", "Welcome", "Completed", "Running"
]
numbers = list(range(0, 5000))

def random_msg():
    return random.choice(messages)

def random_var():
    return random.choice(variables)

def random_num():
    return random.choice(numbers)
with open(OUT, "w") as f:
    for _ in range(N):

        if random.random() < 0.5:
            java_pat, py_pat = random.choice(println_patterns)

            sample = java_pat.format(
                msg=random_msg(),
                var=random_var(),
                num=random_num()
            )
            target = py_pat.format(
                msg=random_msg(),
                var=random_var(),
                num=random_num()
            )
        else:
            java_pat, py_pat = random.choice(print_patterns)

            sample = java_pat.format(
                msg=random_msg(),
                var=random_var(),
                num=random_num()
            )
            target = py_pat.format(
                msg=random_msg(),
                var=random_var(),
                num=random_num()
            )

        obj = {
            "source": f"translate java to python: {sample}",
            "target": target
        }

        f.write(json.dumps(obj) + "\n")

print(f"Generated {N} print/println training samples → {OUT}")
