# auto_tester.py
# Fully automated Java → Python translation tester
# Added BLEU + optional CodeBLEU evaluation

import ast
import math
import torch
from transformers import AutoTokenizer, AutoModelForSeq2SeqLM

# -------- CodeBLEU optional --------
try:
    from codebleu import calc_codebleu
    CODEBLEU_AVAILABLE = True
except:
    CODEBLEU_AVAILABLE = False


MODEL_PATH = "./codet5_trained_prefix/checkpoint-32000"
PREFIX = "translate java to python: "

print("\nLoading model...\n")

tokenizer = AutoTokenizer.from_pretrained(MODEL_PATH)
model = AutoModelForSeq2SeqLM.from_pretrained(MODEL_PATH)

device = "cuda" if torch.cuda.is_available() else "cpu"
model.to(device)

print("Model loaded successfully.\n")


# -----------------------------------------------------
# Generate translation
# -----------------------------------------------------

def generate(java_code):

    text = PREFIX + java_code

    inputs = tokenizer(
        text,
        return_tensors="pt",
        truncation=True
    ).to(device)

    outputs = model.generate(
        **inputs,
        max_length=256,
        num_beams=5,
        early_stopping=True
    )

    return tokenizer.decode(outputs[0], skip_special_tokens=True)


# -----------------------------------------------------
# Syntax check
# -----------------------------------------------------

def syntax_ok(py_code):
    try:
        ast.parse(py_code)
        return True
    except:
        return False


# -----------------------------------------------------
# BLEU score
# -----------------------------------------------------

def bleu_score(reference, prediction):

    ref = reference.split()
    pred = prediction.split()

    if len(pred) == 0:
        return 0.0

    matches = sum(1 for p in pred if p in ref)
    precision = matches / len(pred)

    bp = math.exp(1 - len(ref) / len(pred)) if len(pred) < len(ref) else 1

    return bp * precision


# -----------------------------------------------------
# Test cases
# -----------------------------------------------------

TESTS = [

("Println Basic",
"""System.out.println("Hello World");""",
"""print("Hello World")"""),

("Variables + Print",
"""int a = 10;
int b = 20;
System.out.println(a + b);""",
"""a = 10
b = 20
print(a + b)"""),

("If Condition",
"""if (x > 10) {
    System.out.println("big");
}""",
"""if x > 10:
    print("big")"""),

("For Loop",
"""for (int i = 0; i < 5; i++) {
    System.out.println(i);
}""",
"""for i in range(5):
    print(i)"""),

("While Loop",
"""int i = 0;
while (i < 3) {
    System.out.println(i);
    i++;
}""",
"""i = 0
while i < 3:
    print(i)
    i += 1"""),

("Function",
"""int add(int a, int b) {
    return a + b;
}""",
"""def add(a, b):
    return a + b"""),

("Class + Constructor",
"""class Car {
    int speed;

    Car(int s) {
        this.speed = s;
    }
}""",
"""class Car:
    def __init__(self, s):
        self.speed = s""")
]


# -----------------------------------------------------
# Run tests
# -----------------------------------------------------

print("\n================== TESTING STARTED ==================\n")

passed = 0
bleu_total = 0
codebleu_total = 0

for name, java, expected in TESTS:

    print(f"\n🧪 TEST: {name}")
    print("--------------------------------------------")

    print("Java Input:")
    print(java)

    py = generate(java)

    print("\nPython Output:")
    print(py)

    print("--------------------------------------------")

    if syntax_ok(py):
        print("✅ Syntax OK")
        passed += 1
    else:
        print("❌ Syntax Error")

    # BLEU
    bleu = bleu_score(expected, py)
    bleu_total += bleu
    print(f"BLEU: {bleu:.3f}")

    # CodeBLEU
    if CODEBLEU_AVAILABLE:
        cb = calc_codebleu([expected], [py], lang="python")["codebleu"]
        codebleu_total += cb
        print(f"CodeBLEU: {cb:.3f}")
    else:
        print("CodeBLEU: library not installed")


# -----------------------------------------------------
# Final results
# -----------------------------------------------------

print("\n================== RESULTS ==================\n")

total = len(TESTS)

print(f"Total Tests: {total}")
print(f"Passed:      {passed}")
print(f"Failed:      {total - passed}")

accuracy = (passed / total) * 100
print(f"\nAccuracy:    {accuracy:.2f}%")

avg_bleu = bleu_total / total
print(f"Avg BLEU:    {avg_bleu:.3f}")

if CODEBLEU_AVAILABLE:
    avg_cb = codebleu_total / total
    print(f"Avg CodeBLEU:{avg_cb:.3f}")

print("\n====================================================\n")
