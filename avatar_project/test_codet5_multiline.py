import ast
import re
import torch
from transformers import AutoTokenizer, AutoModelForSeq2SeqLM

MODEL_PATH = "./trained_multiline_model"
PREFIX = "translate java to python: "

print("Loading model...")

tokenizer = AutoTokenizer.from_pretrained(MODEL_PATH)
model = AutoModelForSeq2SeqLM.from_pretrained(MODEL_PATH)

device = "cuda" if torch.cuda.is_available() else "cpu"
model.to(device)

print("Model loaded successfully!\n")

# -------------------------------
# 🔥 PREPROCESS
# -------------------------------
def preprocess(java):
    java = java.replace("} else {", "}\nelse {")
    return java

# -------------------------------
# MODEL
# -------------------------------
def generate(java_code):
    inputs = tokenizer(PREFIX + java_code, return_tensors="pt",
                       truncation=True, padding=True).to(device)

    outputs = model.generate(**inputs, max_length=512, num_beams=5)
    return tokenizer.decode(outputs[0], skip_special_tokens=True).strip()

def normalize_variables(code):
    vars_map = {}
    counter = 1

    tokens = re.findall(r'\b[a-zA-Z_][a-zA-Z0-9_]*\b', code)

    keywords = {"if","else","elif","while","for","print","int","float","return"}

    for t in tokens:
        if t not in keywords and not t.isupper():
            if t not in vars_map:
                vars_map[t] = f"var{counter}"
                counter += 1

    for k, v in vars_map.items():
        code = re.sub(rf'\b{k}\b', v, code)

    return code

def post_process(code):
    code = code.replace("++", " += 1")
    code = code.replace("else if", "elif")
    code = code.replace(";", "")
    code = code.replace("System.out.println", "print")
    return code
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
# ---------------- FOR LOOP ----------------
        m = re.match(r'for \(int (\w+) = (\w+); \1 < (\w+); \1\+\+\)', line)
        if m:
            var, start, end = m.groups()
            add(f"for {var} in range({start}, {end}):")
            stack.append("for")
            indent += 1
            continue
        # ---------------- ELSE IF ----------------
        clean_line = line.replace("}", "").strip()
        m = re.match(r'else if \((.*)\)', clean_line)

        if m:
            # 🔥 pop until we reach an 'if'
            while stack and stack[-1] != "if":
                stack.pop()
                indent = max(indent - 1, 0)

            # pop the matching 'if'
            if stack and stack[-1] == "if":
                stack.pop()
                indent = max(indent - 1, 0)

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

    # 🔥 place inside current block correctly
            add(f"{var} += 1")
            continue
        # SUM
        m = re.match(r'(\w+) = \1 \+ (\w+);', line)
        if m:
            add(f"{m.group(1)} += {m.group(2)}")
            continue
# ---------------- SIMPLE ASSIGNMENT ----------------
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

    import re

    # -------------------------
    # 🔥 CLEAN JAVA (REFERENCE)
    # -------------------------
    ref = ref.replace("System.out.println", "print")
    ref = ref.replace("int ", "")
    ref = ref.replace(";", "")
    ref = ref.replace("{", "").replace("}", "")

    # remove unwanted Java keywords
    ref = re.sub(r'class.*', '', ref)
    ref = re.sub(r'public.*', '', ref)
    ref = re.sub(r'static.*', '', ref)

    # -------------------------
    # 🔥 NORMALIZATION
    # -------------------------
    pred = normalize_variables(pred)
    ref = normalize_variables(ref)

    # lowercase
    pred = pred.lower()
    ref = ref.lower()

    # remove extra spaces
    pred = re.sub(r'\s+', ' ', pred)
    ref = re.sub(r'\s+', ' ', ref)

    # -------------------------
    # 🔥 TOKEN MATCH
    # -------------------------
    ref_tokens = ref.split()
    pred_tokens = pred.split()

    if not pred_tokens:
        return 0

    match = sum(1 for w in pred_tokens if w in ref_tokens)

    return match / len(pred_tokens)

def semantic_check(java, python):
    score = 0
    if "while" in java and "while" in python:
        score += 1
    if "if" in java and "if" in python:
        score += 1
    if "else" in java and "else" in python:
        score += 1
    if "System.out.println" in java and "print" in python:
        score += 1
    return score / 4

# -------------------------------
# 🔥 MANUAL EVALUATION
# -------------------------------
def manual_evaluation(generated):

    print("\nPaste MANUAL correct Python code (END):\n")
    lines = []
    while True:
        line = input()
        if line.strip() == "END":
            break
        lines.append(line)

    manual = "\n".join(lines)

    # 🔥 normalize both codes (REMOVE formatting differences)
    def normalize(code):
        code = code.strip()
        code = re.sub(r'\s+', ' ', code)  # remove extra spaces
        return code

    gen_norm = normalize(generated)
    man_norm = normalize(manual)

    # 🔥 token-based matching
    gen_tokens = gen_norm.split()
    man_tokens = man_norm.split()

    total = max(len(gen_tokens), len(man_tokens))
    match = sum(1 for t in gen_tokens if t in man_tokens)

    acc = (match / total) * 100 if total > 0 else 0
    print("\n===== MANUAL EVALUATION =====")
    print(f"Token Match: {match}/{total}")
    print(f"Accuracy: {acc:.2f}%")
    print("=============================")

def codebleu_like(python_code):

    # syntax check
    try:
        ast.parse(python_code)
        syntax_score = 1
    except:
        syntax_score = 0

    # keyword matching (structure awareness)
    keywords = ["if", "else", "while", "for", "print"]
    keyword_score = sum(1 for k in keywords if k in python_code) / len(keywords)

    # simple structure weight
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

    py = rule_based_translate(java_code)
    py = post_process(py)

    if len(py.strip()) < 10:
        py = generate(java_code)

    print("\n===== GENERATED PYTHON =====\n")
    print(py)

    print("\n===== ANALYSIS =====")
    print("Syntax:", "OK" if syntax_ok(py) else "ERROR")

    print("\n===== SCORES =====")
    print("BLEU:", round(bleu(java_code, py), 3))
    print("Semantic:", round(semantic_check(java_code, py), 3))
    print("CodeBLEU:", codebleu_like(py))
    # 🔥 ASK FOR MANUAL
    ch = input("\nDo manual evaluation? (y/n): ")
    if ch.lower() == "y":
        manual_evaluation(py)

# -------------------------------
if __name__ == "__main__":
    run()
