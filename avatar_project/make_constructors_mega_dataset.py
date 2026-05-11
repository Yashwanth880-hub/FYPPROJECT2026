# make_constructors_mega_dataset.py
import json, random

OUT = "constructors_mega_25k.jsonl"
SAMPLES = 25000

NAMES = ["Student", "Person", "Car", "Item", "User"]
VARS = ["x","y","z","a","b","c"]

def java_constructor_class():
    cls = random.choice(NAMES)
    v1, v2 = random.choice(VARS), random.choice(VARS)

    java = f"""
class {cls} {{
    int {v1};
    int {v2};

    {cls}(int {v1}, int {v2}) {{
        this.{v1} = {v1};
        this.{v2} = {v2};
    }}
}}
"""
    py = f"""
class {cls}:
    def __init__(self, {v1}, {v2}):
        self.{v1} = {v1}
        self.{v2} = {v2}
"""
    return java, py

def java_constructor_default():
    cls = random.choice(NAMES)
    java = f"""
class {cls} {{
    {cls}() {{
        System.out.println("OK");
    }}
}}
"""
    py = f"""
class {cls}:
    def __init__(self):
        print("OK")
"""
    return java, py

G = [java_constructor_class, java_constructor_default]

with open(OUT,"w") as f:
    for _ in range(SAMPLES):
        java, py = random.choice(G)()
        f.write(json.dumps({
            "source":"translate java to python: "+java,
            "target":py
        })+"\n")

print(f"Generated {SAMPLES} constructor samples → {OUT}")
