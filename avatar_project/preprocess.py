# preprocess.py
import json

def save_jsonl(java_file, py_file, out_file):
    with open(java_file, "r", encoding="utf-8") as jf, \
         open(py_file, "r", encoding="utf-8") as pf, \
         open(out_file, "w", encoding="utf-8") as out:

        for j, p in zip(jf, pf):
            j = j.strip()
            p = p.strip()
            if not j or not p:
                continue

            entry = {
                "source": j,
                "target": p
            }
            out.write(json.dumps(entry, ensure_ascii=False) + "\n")

    print(f"Created {out_file}")

# Train
save_jsonl("java_train_clean.txt", "python_train_clean.txt", "train.jsonl")

# Valid
save_jsonl("java_valid_clean.txt", "python_valid_clean.txt", "valid.jsonl")

# Test
save_jsonl("java_test_clean.txt", "python_test_clean.txt", "test.jsonl")
