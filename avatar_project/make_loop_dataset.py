import json, random

def gen_for_loop():
    i = random.choice(["i", "j", "k", "idx"])
    start = random.randint(0, 3)
    end = random.randint(4, 20)

    action = random.choice([
        f'System.out.println({i});',
        f'{i}++; System.out.println({i});',
        f'System.out.println({i} * {i});',
        f'if ({i} % 2 == 0) System.out.println({i});',
        f'if ({i} < 5) System.out.println({i});',
    ])

    java = f"for (int {i} = {start}; {i} < {end}; {i}++) {{ {action} }}"

    # Python conversion
    body_lines = []
    for part in action.split(";"):
        part = part.strip()
        if not part:
            continue
        if "println" in part:
            val = part[part.find("(")+1 : part.rfind(")")]
            body_lines.append(f"print({val})")
        elif part.endswith("++"):
            var = part.replace("++", "")
            body_lines.append(f"{var} += 1")
        elif part.startswith("if"):
            cond = part[3: part.find(")")+1]
            val = part[part.find("(")+1 : part.rfind(")")]
            body_lines.append(f"if {cond}:")
            body_lines.append(f"    print({val})")

    python = "for {i} in range(%d, %d):\n" % (start, end)
    python += "\n".join("    " + line for line in body_lines)

    return java, python


data = []
for _ in range(20000):
    j, p = gen_for_loop()
    data.append({"source": "translate java to python: " + j, "target": p})

with open("loop_singleline_20k.jsonl", "w") as f:
    for item in data:
        f.write(json.dumps(item) + "\n")

print("Generated 20,000 loop examples → loop_singleline_20k.jsonl")
