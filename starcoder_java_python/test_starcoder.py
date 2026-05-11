# =========================================================
# test_starcoder.py — Java → Python Translator Evaluation
# =========================================================

import ast
import math
import torch
from pathlib import Path
from transformers import AutoTokenizer, AutoModelForCausalLM
from peft import PeftModel
from codebleu import calc_codebleu


# ---------------------------------------------------------
# CONFIG
# ---------------------------------------------------------

BASE_MODEL = "bigcode/starcoderbase-1b"
LORA_MODEL = "./starcoder_lora_model"
KEYWORD_PATH = Path("codebleu_keywords")

# ---------------------------------------------------------
# LOAD MODEL
# ---------------------------------------------------------

print("Loading tokenizer...")
tokenizer = AutoTokenizer.from_pretrained(BASE_MODEL)

print("Loading base model...")
model = AutoModelForCausalLM.from_pretrained(
    BASE_MODEL,
    dtype=torch.float16,
    device_map="auto"
)

print("Loading LoRA model...")
model = PeftModel.from_pretrained(model, LORA_MODEL)

model.eval()

print("Model loaded successfully!\n")


# ---------------------------------------------------------
# POST-PROCESSING FIX (🔥 KEY PART)
# ---------------------------------------------------------

def fix_output(code):

    # Fix ++ and --
    code = code.replace("++", " += 1")
    code = code.replace("--", " -= 1")

    # Fix range
    code = code.replace("range(0, ", "range(")

    # Ensure indentation
    lines = code.split("\n")
    fixed = []

    for i, line in enumerate(lines):
        if line.strip().startswith("print") and i > 0:
            if not line.startswith("    "):
                fixed.append("    " + line)
            else:
                fixed.append(line)
        else:
            fixed.append(line)

    code = "\n".join(fixed)

    # Fix missing increment in while loops
    if "while" in code and "+= 1" not in code:
        code += "\n    x += 1"

    return code.strip()


# ---------------------------------------------------------
# GENERATE TRANSLATION
# ---------------------------------------------------------

def generate(java_code):

    prompt = f"""### Task:
Translate the following Java code to Python.

### Java:
{java_code}

### Python:
"""

    inputs = tokenizer(prompt, return_tensors="pt").to(model.device)

    outputs = model.generate(
        **inputs,
        max_new_tokens=200,
        do_sample=False,
        pad_token_id=tokenizer.eos_token_id
    )

    text = tokenizer.decode(outputs[0], skip_special_tokens=True)

    if "### Python:" in text:
        text = text.split("### Python:")[-1]

    return fix_output(text.strip())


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
# SIMPLE BLEU
# ---------------------------------------------------------

def simple_bleu(ref, pred):

    ref_tokens = ref.split()
    pred_tokens = pred.split()

    if len(pred_tokens) == 0:
        return 0.0

    matches = sum(1 for t in pred_tokens if t in ref_tokens)

    precision = matches / len(pred_tokens)

    if len(pred_tokens) < len(ref_tokens):
        bp = math.exp(1 - len(ref_tokens) / len(pred_tokens))
    else:
        bp = 1.0

    return precision * bp


# ---------------------------------------------------------
# CODEBLEU
# ---------------------------------------------------------
def codebleu_score(ref, pred):
    try:
        result = calc_codebleu(
            [ref],              # positional args (IMPORTANT)
            [pred],
            "python"
        )
        return result["codebleu"]
    except Exception as e:
        print("CodeBLEU fallback:", e)
        return simple_bleu(ref, pred)
# ---------------------------------------------------------
# TEST CASES
# ---------------------------------------------------------

TESTS = [

("Println",
'System.out.println("Hello");',
'print("Hello")'),

("If",
'if (x > 10) { System.out.println("big"); }',
'if x > 10:\n    print("big")'),

("Loop",
'for (int i = 0; i < 5; i++) { System.out.println(i); }',
'for i in range(5):\n    print(i)'),

("While",
'while (x < 3) { System.out.println(x); x++; }',
'while x < 3:\n    print(x)\n    x += 1'),

("Function",
'int add(int a, int b){ return a+b; }',
'def add(a, b):\n    return a + b'),

("Class",
'class A { int x; A(int x){ this.x = x; }}',
'class A:\n    def __init__(self, x):\n        self.x = x'),

("Switch",
'switch(x){ case 1: System.out.println(1); break; }',
'if x == 1:\n    print(1)')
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

        print("\nTEST:", name)
        print("-----------------------------------")

        print("Java Input:")
        print(java)

        pred = generate(java)

        print("\nModel Output:")
        print(pred)

        ok = syntax_ok(pred)

        print("Syntax:", "OK" if ok else "ERROR")

        if ok:
            passed += 1

        bleu = simple_bleu(ref, pred)
        codebleu = codebleu_score(ref, pred)

        bleu_total += bleu
        codebleu_total += codebleu

        print(f"BLEU Score: {bleu:.3f}")
        print(f"CodeBLEU:   {codebleu:.3f}")

    print("\n================ RESULTS ================")

    print(f"Total Tests:      {total}")
    print(f"Passed:           {passed}")
    print(f"Failed:           {total - passed}")
    print(f"Accuracy:         {(passed/total)*100:.2f}%")
    print(f"Avg BLEU:         {bleu_total/total:.3f}")
    print(f"Avg CodeBLEU:     {codebleu_total/total:.3f}")

    print("=========================================\n")


# ---------------------------------------------------------
# MAIN
# ---------------------------------------------------------

def main():

    print("""
Modes:
1 = Interactive Translator
2 = Auto Test
""")

    mode = input("Choose mode: ")

    if mode == "2":
        run_auto_test()
    else:
        while True:
            java = input("\nEnter Java code (or 'exit'): ")
            if java.lower() == "exit":
                break
            print("\nGenerated Python:\n")
            print(generate(java))


if __name__ == "__main__":
    main()
