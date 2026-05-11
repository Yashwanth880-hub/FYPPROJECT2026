# make_switchcase_20k.py
import json
import random

OUT = "switchcase_20k.jsonl"
SAMPLES = 20000

def make_switch_case():
    var = random.choice(["x", "n", "code", "op"])
    c1 = random.randint(1,5)
    c2 = c1 + random.randint(1,5)

    java = (
        f"switch({var}){{ "
        f"case {c1}: System.out.println({c1}); break; "
        f"case {c2}: System.out.println({c2}); break; "
        f"default: System.out.println(-1); }}"
    )

    py = (
        f"match {var}:\n"
        f"    case {c1}:\n"
        f"        print({c1})\n"
        f"    case {c2}:\n"
        f"        print({c2})\n"
        f"    case _:\n"
        f"        print(-1)"
    )

    return java, py


with open(OUT, "w") as f:
    for _ in range(SAMPLES):
        java, py = make_switch_case()
        item = {
            "source": "translate java to python: " + java,
            "target": py
        }
        f.write(json.dumps(item) + "\n")

print(f"Generated {SAMPLES} switch-case samples → {OUT}")
