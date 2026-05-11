files = [
    "println_mega_50k.jsonl",
    "loops_mega_30k.jsonl",
    "conditions_mega_25k.jsonl",
    "functions_mega_20k.jsonl",
    "oop_mega_30k.jsonl",
    "nested_loops_arrays_maps_25k.jsonl"
]

out = "data/combined_dataset.jsonl"

import os
os.makedirs("data", exist_ok=True)

with open(out, "w") as w:
    for f in files:
        print("Adding:", f)
        with open(f, "r") as r:
            for line in r:
                w.write(line)

print("Merged dataset saved →", out)
