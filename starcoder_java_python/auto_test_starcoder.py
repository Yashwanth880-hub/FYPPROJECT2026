import subprocess
import re

def run_test(java_code):
    process = subprocess.Popen(
        ["python", "test_starcoder_multiline.py"],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True
    )

    try:
        out, err = process.communicate(java_code + "\nEND\nn\n", timeout=20)
        return out
    except:
        process.kill()
        return "ERROR"

# load dataset
with open("dataset_final.txt", "r") as f:
    data = f.read()

programs = data.split("class ")

results = []
bleu_scores = []
codebleu_scores = []

for idx, p in enumerate(programs):
    if p.strip() == "":
        continue

    print(f"Running program {idx}")

    java_code = "class " + p
    output = run_test(java_code)

    # check fixed syntax
    if "Syntax FIXED: OK" in output:
        results.append("OK")
    else:
        results.append("FAIL")

    # extract BLEU (FIXED)
    bleu_match = re.search(r'BLEU FIXED:\s*([0-9.]+)', output)
    if bleu_match:
        bleu_scores.append(float(bleu_match.group(1)))

    # extract CodeBLEU (FIXED)
    codebleu_match = re.search(r'CodeBLEU FIXED:\s*([0-9.]+)', output)
    if codebleu_match:
        codebleu_scores.append(float(codebleu_match.group(1)))

# final metrics
total = len(results)
correct = results.count("OK")
accuracy = (correct / total) * 100 if total > 0 else 0

avg_bleu = sum(bleu_scores) / len(bleu_scores) if bleu_scores else 0
avg_codebleu = sum(codebleu_scores) / len(codebleu_scores) if codebleu_scores else 0

print("\n===== STARCODER FINAL METRICS =====")
print(f"Total Programs: {total}")
print(f"Correct (FIXED): {correct}")
print(f"Failed: {results.count('FAIL')}")
print(f"Accuracy: {accuracy:.2f}%")
print(f"Average BLEU (FIXED): {avg_bleu:.3f}")
print(f"Average CodeBLEU (FIXED): {avg_codebleu:.3f}")
