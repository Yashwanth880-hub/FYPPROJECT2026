import json
def add_prefix(in_file, out_file):
    with open(in_file, "r") as f, open(out_file, "w") as w:
        for line in f:
            data = json.loads(line)
            source = data["source"]
            target = data["target"]

            new_source = "translate java to python: " + source
            data["source"] = new_source

            w.write(json.dumps(data) + "\n")
add_prefix("train.jsonl", "train_prefix.jsonl")
add_prefix("valid.jsonl", "valid_prefix.jsonl")
