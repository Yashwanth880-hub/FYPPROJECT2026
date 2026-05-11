# make_switch_case_mega_dataset.py
import json, random

OUT = "switch_case_mega_20k.jsonl"
SAMPLES = 20000

VARS = ["x", "n", "value", "code"]
STRS = ['"hi"', '"ok"', '"done"', '"yes"', '"no"']

def gen_switch_int():
    v = random.choice(VARS)
    c1, c2 = random.randint(1,9), random.randint(10,20)
    java = f"""
switch({v}) {{
    case {c1}: System.out.println("A"); break;
    case {c2}: System.out.println("B"); break;
    default: System.out.println("Z");
}}
"""
    py = f"""
if {v} == {c1}:
    print("A")
elif {v} == {c2}:
    print("B")
else:
    print("Z")
"""
    return java, py

def gen_switch_string():
    v = "s"
    c1, c2 = random.choice(STRS), random.choice(STRS)
    java = f"""
switch({v}) {{
    case {c1}: System.out.println("ONE"); break;
    case {c2}: System.out.println("TWO"); break;
    default: System.out.println("OTHER");
}}
"""
    py = f"""
if {v} == {c1}:
    print("ONE")
elif {v} == {c2}:
    print("TWO")
else:
    print("OTHER")
"""
    return java, py

G = [gen_switch_int, gen_switch_string]

with open(OUT,"w") as f:
    for _ in range(SAMPLES):
        java, py = random.choice(G)()
        f.write(json.dumps({
            "source": "translate java to python: " + java,
            "target": py
        })+"\n")

print(f"Generated {SAMPLES} switch-case samples → {OUT}")
