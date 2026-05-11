# make_exceptions_mega_dataset.py
import json, random

OUT = "exceptions_mega_20k.jsonl"
SAMPLES = 20000

VARS = ["x", "y", "z", "n"]

def gen_simple_try():
    v = random.choice(VARS)
    java = f"""
try {{
    int a = 10 / {v};
}} catch (Exception e) {{
    System.out.println("error");
}}
"""
    py = f"""
try:
    a = 10 / {v}
except Exception:
    print("error")
"""
    return java, py

def gen_try_finally():
    v = random.choice(VARS)
    java = f"""
try {{
    int a = 5 + {v};
}} finally {{
    System.out.println("done");
}}
"""
    py = f"""
try:
    a = 5 + {v}
finally:
    print("done")
"""
    return java, py

def gen_multi_catch():
    v = random.choice(VARS)
    java = f"""
try {{
    int a = 10 / {v};
}} catch (ArithmeticException e) {{
    System.out.println("math");
}} catch (Exception e) {{
    System.out.println("other");
}}
"""
    py = f"""
try:
    a = 10 / {v}
except ZeroDivisionError:
    print("math")
except Exception:
    print("other")
"""
    return java, py

G = [gen_simple_try, gen_try_finally, gen_multi_catch]

with open(OUT,"w") as f:
    for _ in range(SAMPLES):
        java, py = random.choice(G)()
        f.write(json.dumps({
            "source": "translate java to python: " + java,
            "target": py
        })+"\n")

print(f"Generated {SAMPLES} exception samples → {OUT}")
