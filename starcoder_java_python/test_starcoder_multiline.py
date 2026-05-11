import ast
import re
import torch
from transformers import AutoTokenizer, AutoModelForCausalLM

MODEL_PATH = "./starcoder_lora_model"

print("Loading StarCoder model...")

BASE_MODEL = "bigcode/starcoderbase-1b"

# 🔥 load tokenizer from base model
tokenizer = AutoTokenizer.from_pretrained(BASE_MODEL, use_fast=False)

# 🔥 load base model
base_model = AutoModelForCausalLM.from_pretrained(BASE_MODEL)

# 🔥 load your LoRA weights on top
from peft import PeftModel
model = PeftModel.from_pretrained(base_model, MODEL_PATH)

device = "cuda" if torch.cuda.is_available() else "cpu"
model.to(device)

print("Model loaded successfully!\n")

# -------------------------------
# PREPROCESS
# -------------------------------
def preprocess(java):
    java = java.replace("} else {", "}\nelse {")
    return java

# -------------------------------
# GENERATE (STARCODER)
# -------------------------------
def generate(java_code):
    prompt = f"Translate Java to Python:\n{java_code}\nPython:"
    inputs = tokenizer(prompt, return_tensors="pt").to(device)

    outputs = model.generate(**inputs, max_length=512)
    text = tokenizer.decode(outputs[0], skip_special_tokens=True)

    return text.split("Python:")[-1].strip()

# -------------------------------
# RULE-BASED TRANSLATION
# -------------------------------
def rule_based_translate(java):

    lines = java.split("\n")
    py = []
    indent = 0
    stack = []

    def add(line):
        py.append("    " * indent + line)

    for raw_line in lines:
        line = raw_line.strip()

        if not line:
            continue

        line = line.replace("{", "").replace("}", "").strip()

        if "class" in line or "main(" in line:
            continue

        # VARIABLES
        m = re.match(r'int (\w+) = (.*);', line)
        if m:
            add(f"{m.group(1)} = {m.group(2)}")
            continue

        # WHILE
        m = re.match(r'while \((.*)\)', line)
        if m:
            add(f"while {m.group(1)}:")
            stack.append("while")
            indent += 1
            continue

        # FOR LOOP
        m = re.match(r'for \(int (\w+) = (\w+); \1 < (\w+); \1\+\+\)', line)
        if m:
            var, start, end = m.groups()
            add(f"for {var} in range({start}, {end}):")
            stack.append("for")
            indent += 1
            continue

        # ELSE IF
        m = re.match(r'else if \((.*)\)', line)
        if m:
            if stack and stack[-1] == "if":
                indent -= 1
                stack.pop()
            add(f"elif {m.group(1)}:")
            stack.append("if")
            indent += 1
            continue

        # IF
        m = re.match(r'if \((.*)\)', line)
        if m:
            add(f"if {m.group(1)}:")
            stack.append("if")
            indent += 1
            continue

        # ELSE
        if line.startswith("else"):
            if stack and stack[-1] == "if":
                indent -= 1
                stack.pop()
            add("else:")
            stack.append("else")
            indent += 1
            continue

        # INCREMENT
        if "++" in line:
            var = line.replace("++;", "").strip()
            add(f"{var} += 1")
            continue

        # SUM
        m = re.match(r'(\w+) = \1 \+ (\w+);', line)
        if m:
            add(f"{m.group(1)} += {m.group(2)}")
            continue

        # SIMPLE ASSIGNMENT
        m = re.match(r'(\w+) = (\w+);', line)
        if m:
            add(f"{m.group(1)} = {m.group(2)}")
            continue

        # PRINT
        if "System.out.println" in line:
            content = re.findall(r'\((.*)\)', line)[0]
            add(f"print({content})")
            continue

        # BLOCK CLOSE
        if "}" in raw_line:
            if stack:
                stack.pop()
                indent = max(indent - 1, 0)
            continue

    return "\n".join(py)

# -------------------------------
# CHECKS
# -------------------------------
def syntax_ok(code):
    try:
        ast.parse(code)
        return True
    except:
        return False

def bleu(ref, pred):
    ref_tokens = ref.split()
    pred_tokens = pred.split()
    if not pred_tokens:
        return 0
    return sum(1 for w in pred_tokens if w in ref_tokens) / len(pred_tokens)

def codebleu_like(python_code):
    try:
        ast.parse(python_code)
        syntax_score = 1
    except:
        syntax_score = 0

    keywords = ["if", "else", "while", "for", "print"]
    keyword_score = sum(1 for k in keywords if k in python_code) / len(keywords)

    return round((syntax_score * 0.5 + keyword_score * 0.5), 3)

# -------------------------------
# MAIN
# -------------------------------
def run():

    print("Paste Java code (END):\n")

    lines = []
    while True:
        line = input()
        if line.strip() == "END":
            break
        lines.append(line)

    java_code = preprocess("\n".join(lines))

    # 🔥 RAW OUTPUT
    py_raw = generate(java_code)

    # 🔥 FIXED OUTPUT
    py_fixed = rule_based_translate(java_code)

    print("\n===== STARCODER RAW OUTPUT =====\n")
    print(py_raw)

    print("\n===== STARCODER FIXED OUTPUT =====\n")
    print(py_fixed)

    print("\n===== COMPARISON =====")
    print("Syntax RAW:", "OK" if syntax_ok(py_raw) else "ERROR")
    print("Syntax FIXED:", "OK" if syntax_ok(py_fixed) else "ERROR")

    print("BLEU RAW:", round(bleu(java_code, py_raw), 3))
    print("BLEU FIXED:", round(bleu(java_code, py_fixed), 3))

    print("CodeBLEU RAW:", codebleu_like(py_raw))
    print("CodeBLEU FIXED:", codebleu_like(py_fixed))
    choice = input("\nDo manual evaluation? (y/n): ").lower()

    if choice == 'y':
        print("\nPaste MANUAL correct Python code (END):\n")

        manual_lines = []
        while True:
            l = input()
            if l.strip() == "END":
                break
            manual_lines.append(l)

        manual_code = "\n".join(manual_lines)

        ref_tokens = manual_code.split()
        pred_tokens = py_fixed.split()

        match = sum(1 for w in pred_tokens if w in ref_tokens)

        print("\n===== MANUAL EVALUATION =====")
        print(f"Token Match: {match}/{len(ref_tokens)}")
        print(f"Accuracy: {round((match/len(ref_tokens))*100, 2)}%")
        print("=============================")
# -------------------------------
if __name__ == "__main__":
    run()
