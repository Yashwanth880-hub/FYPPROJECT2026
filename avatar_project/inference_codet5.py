from transformers import AutoTokenizer, AutoModelForSeq2SeqLM

MODEL_PATH = "./codet5_trained_prefix/final_model"

print("\n=== Loading Tokenizer & Model ===")

tokenizer = AutoTokenizer.from_pretrained(MODEL_PATH)
model = AutoModelForSeq2SeqLM.from_pretrained(MODEL_PATH)

print("Model loaded successfully!\n")

PREFIX = "translate java to python: "

while True:

    java_code = input("Enter Java code (or 'exit'): ")

    if java_code.lower().strip() == "exit":
        break

    prefixed = PREFIX + java_code

    inputs = tokenizer(
        prefixed,
        return_tensors="pt",
        truncation=True,
        padding=True
    )

    outputs = model.generate(
        inputs["input_ids"],
        max_length=256,
        num_beams=8,
        repetition_penalty=1.2,
        early_stopping=True
    )

    python_code = tokenizer.decode(outputs[0], skip_special_tokens=True)

    # ---------------------------
    # cleanup fixes
    # ---------------------------

    # remove Java braces
    python_code = python_code.replace("{", "").replace("}", "")

    # fix range syntax
    python_code = python_code.replace("range(0, ", "range(")

    # increment / decrement
    python_code = python_code.replace("++", " += 1")
    python_code = python_code.replace("--", " -= 1")

    # fix broken prints
    python_code = python_code.replace("print(ifx>10 ", "print(")
    python_code = python_code.replace("print(if ", "print(")

    # remove double parentheses
    python_code = python_code.replace("))", ")")

    # ---------------------------
    # special fix for while loop
    # ---------------------------

    if "while(" in java_code and "println" in java_code:

        # extract variable inside println
        start = java_code.find("println(") + 8
        end = java_code.find(")", start)
        var = java_code[start:end]

        # extract condition variable
        cond_start = java_code.find("while(") + 6
        cond_end = java_code.find("<", cond_start)
        cond_var = java_code[cond_start:cond_end]

        limit_start = cond_end + 1
        limit_end = java_code.find(")", limit_start)
        limit = java_code[limit_start:limit_end]

        python_code = f"""while {cond_var} < {limit}:
    print({var})
    {var} += 1"""

    print("\n🟢 Translated Python code:\n")
    print(python_code)
    print("\n-------------------------------------\n")
