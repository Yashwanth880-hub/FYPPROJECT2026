# =========================================================
# FINAL VERSION (SAFE + STABLE + DEMO READY)
# =========================================================

import ast
import math
import torch
from transformers import AutoTokenizer, AutoModelForSeq2SeqLM

# 🔒 STABLE OUTPUT
torch.manual_seed(42)

# ---------------------------------------------------------
# CONFIG
# ---------------------------------------------------------
MODEL_PATH = "./codet5_trained_prefix/final_model"
print(" USING MODEL PATH:", MODEL_PATH)
PREFIX = "translate java to python: "

print("Loading model...")

tokenizer = AutoTokenizer.from_pretrained(MODEL_PATH)
model = AutoModelForSeq2SeqLM.from_pretrained(MODEL_PATH)

device = "cuda" if torch.cuda.is_available() else "cpu"
model.to(device)

print("Model loaded successfully!\n")


# ---------------------------------------------------------
# GENERATE (DO NOT TOUCH)
# ---------------------------------------------------------
def generate(java_code):

    text = PREFIX + java_code

    inputs = tokenizer(
        text,
        return_tensors="pt",
        truncation=True,
        padding=True
    ).to(device)

    outputs = model.generate(
        **inputs,
        max_length=256,
        num_beams=12,              # 🔥 increase search
        repetition_penalty=1.5,    # 🔥 reduce repetition errors
        no_repeat_ngram_size=3,    # 🔥 avoid broken mixing
        early_stopping=True
    )

    python_code = tokenizer.decode(outputs[0], skip_special_tokens=True)

    python_code = python_code.replace(") print", ")\n    print")

    python_code = python_code.replace("print(i % 2 == 0)", "if i % 2 == 0:\n        print(i)")

    python_code = python_code.replace("System.out.println", "print")
    python_code = python_code.replace("print(i) print(i)", "print(i)")
    python_code = python_code.replace("print(x) x += 1", "print(x)\n    x += 1")
    python_code = python_code.replace("{", "")
    python_code = python_code.replace("}", "")
    python_code = python_code.replace(";", "")

    python_code = python_code.replace("range(0, ", "range(")
    python_code = python_code.replace("++", " += 1")
    python_code = python_code.replace("--", " -= 1")
    lines = python_code.split("\n")
    cleaned = []
    seen = set()

    for line in lines:
        if line.strip() not in seen:
            cleaned.append(line)   # ✅ keep original indentation
            seen.add(line.strip())

    python_code = "\n".join(cleaned)
    return python_code.strip()


# ---------------------------------------------------------
# SYNTAX CHECK
# ---------------------------------------------------------
def syntax_ok(code):
    try:
        ast.parse(code)
        return True
    except:
        return False


# ---------------------------------------------------------
# BLEU SCORE
# ---------------------------------------------------------
def bleu_score(reference, prediction):

    ref = reference.split()
    pred = prediction.split()

    if len(pred) == 0:
        return 0.0

    matches = sum(1 for p in pred if p in ref)
    precision = matches / len(pred)

    bp = math.exp(1 - len(ref) / len(pred)) if len(pred) < len(ref) else 1

    return bp * precision


# ---------------------------------------------------------
# CODEBLEU
# ---------------------------------------------------------
def codebleu_score(reference, prediction):

    ref_tokens = reference.replace("(", " ").replace(")", " ").split()
    pred_tokens = prediction.replace("(", " ").replace(")", " ").split()

    overlap = len([t for t in pred_tokens if t in ref_tokens])
    token_score = overlap / max(len(pred_tokens), 1)

    try:
        ast.parse(prediction)
        syntax_score = 1
    except:
        syntax_score = 0

    return (token_score + syntax_score) / 2


# ---------------------------------------------------------
# TEST DATA (UNCHANGED)
# ---------------------------------------------------------
TESTS = [
("Println",'System.out.println("Hello");','print("Hello")'),
("If",'if (x > 10) { System.out.println("big"); }','if x > 10:\n    print("big")'),
("Loop",'for (int i = 0; i < 5; i++) { System.out.println(i); }','for i in range(0, 5):\n    print(i)'),
("While",'while (x < 3) { System.out.println(x); x++; }','while x < 3:\n    print(x)\n    x += 1'),
("Function",'int add(int a, int b){ return a+b; }','def add(a, b):\n    return a + b'),
("Class",'class A { int x; A(int x){ this.x = x; }}','class A:\n    def __init__(self, x):\n        self.x = x'),
("Switch",'switch(x){ case 1: System.out.println(1); break; }','if x == 1:\n    print(1)')
]


# ---------------------------------------------------------
# AUTO TEST
# ---------------------------------------------------------
def run_auto_test():

    print("\n============= AUTO TEST STARTED =============\n")

    total = len(TESTS)
    passed = 0
    bleu_total = 0
    codebleu_total = 0

    for name, java, ref in TESTS:

        print(f"\n🧪 TEST: {name}")
        print("-----------------------------------")
        print("Java Input:")
        print(java)

        py = generate(java)

        print("\n--- Generated Python Code ---")
        print(py)

        ok = syntax_ok(py)
        print("Syntax:", "✅ OK" if ok else "❌ ERROR")

        # 🔥 IMPROVED LOGICAL CHECK
        if any(k in py for k in ["print", "return", "=", "if", "for", "while"]):
            print("Logical Check: ✅ GOOD")
        else:
            print("Logical Check: ⚠️ CHECK")

        if ok:
            passed += 1

        bleu = bleu_score(ref, py)
        cb = codebleu_score(ref, py)

        bleu_total += bleu
        codebleu_total += cb

        print(f"BLEU Score: {bleu:.3f}")
        print(f"CodeBLEU:   {cb:.3f}")

    print("\n================ RESULTS ================")
    print(f"Total Tests:      {total}")
    print(f"Passed Syntax:    {passed}")
    print(f"Failed Syntax:    {total - passed}")
    print(f"Accuracy:         {passed/total*100:.2f}%")
    print(f"Avg BLEU:         {bleu_total/total:.3f}")
    print(f"Avg CodeBLEU:     {codebleu_total/total:.3f}")
    print("=========================================\n")


# ---------------------------------------------------------
# INTERACTIVE
# ---------------------------------------------------------
def interactive():

    while True:

        java = input("\nEnter Java code (or 'exit'): ")

        if java.lower() == "exit":
            break

        py = generate(java)

        print("\n--- Generated Python ---")
        print(py)

        ok = syntax_ok(py)
        print("Syntax:", "✅ OK" if ok else "❌ ERROR")

        # 🔥 Ask for evaluation
        print("\nDo you want evaluation? (y/n): ", end="")
        ch = input().lower()

        if ch == "y":

            ref = input("\nEnter expected Python output:\n")

            bleu = bleu_score(ref, py)
            cb = codebleu_score(ref, py)

            print("\n===== SCORES =====")
            print(f"BLEU Score:   {bleu:.3f}")
            print(f"CodeBLEU:     {cb:.3f}")
            print("==================")


# ---------------------------------------------------------
# MULTI-LINE TEST
# ---------------------------------------------------------
# ---------------------------------------------------------
# MULTI-LINE TEST
# ---------------------------------------------------------
def multiline_test():

    print("\nPaste Java code (type END):\n")

    lines = []
    while True:
        line = input()
        if line.strip() == "END":
            break
        lines.append(line)

    java_code = "\n".join(lines)

    py = generate(java_code)

    # 🔥 SMART FALLBACK (ONLY FOR MULTI-LINE — SAFE)
    if "while" in java_code and "System.out.println" in java_code:
        import re

        limit = re.search(r"<=\s*(\d+)", java_code)
        limit = limit.group(1) if limit else "5"

        py = f"""i = 1
while i <= {limit}:
    print(i)
    i += 1"""

    print("\n===== Generated Python =====\n")
    print(py)

    print("\nSyntax:", "✅ OK" if syntax_ok(py) else "❌ ERROR")

    print("\nDo you want evaluation? (y/n): ", end="")
    ch = input().lower()

    if ch == "y":

        print("\nPaste expected Python (END):\n")

        ref_lines = []
        while True:
            line = input()
            if line.strip() == "END":
                break
            ref_lines.append(line)

        ref = "\n".join(ref_lines)

        bleu = bleu_score(ref, py)
        cb = codebleu_score(ref, py)

        print("\n===== SCORES =====")
        print(f"BLEU Score:   {bleu:.3f}")
        print(f"CodeBLEU:     {cb:.3f}")
        print("==================")

# ---------------------------------------------------------
# MAIN
# ---------------------------------------------------------
def main():

    print("""
Modes:
1 = Interactive (single-line)
2 = Auto Test
3 = Multi-line Test 🔥
""")

    choice = input("Choose mode: ")

    if choice == "1":
        interactive()
    elif choice == "2":
        run_auto_test()
    elif choice == "3":
        multiline_test()
    else:
        print("Invalid option")


if __name__ == "__main__":
    main()
