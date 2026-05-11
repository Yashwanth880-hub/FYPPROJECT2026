import argparse
from datasets import load_dataset
from transformers import (
    AutoTokenizer,
    AutoModelForSeq2SeqLM,
    DataCollatorForSeq2Seq,
    Seq2SeqTrainer,
    Seq2SeqTrainingArguments,
)
import torch

# ==========================
# CONFIG
# ==========================

MODEL_NAME = "./codet5_trained/model"
PREFIX = "translate java to python: "

parser = argparse.ArgumentParser()
parser.add_argument("--max_steps", type=int, default=8000)
args = parser.parse_args()

print("\n=== Loading Dataset (PREFIX VERSION) ===\n")

dataset = load_dataset(
    "json",
    data_files={
        "train": "train_prefix.jsonl",
        "validation": "valid_prefix.jsonl",
    }
)

# ==========================
# Load Tokenizer + Model
# ==========================

print("\n=== Loading Tokenizer & Model ===\n")

tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)
model = AutoModelForSeq2SeqLM.from_pretrained(MODEL_NAME)

# ==========================
# Preprocessing
# ==========================

def preprocess(batch):

    sources = [PREFIX + s for s in batch["source"]]
    targets = batch["target"]

    model_inputs = tokenizer(
        sources,
        max_length=256,
        truncation=True,
        padding="max_length"
    )

    labels = tokenizer(
        targets,
        max_length=256,
        truncation=True,
        padding="max_length"
    )

    model_inputs["labels"] = labels["input_ids"]

    return model_inputs


print("\n=== Tokenizing Dataset ===\n")

tokenized_train = dataset["train"].map(
    preprocess,
    batched=True,
    batch_size=512
)

tokenized_valid = dataset["validation"].map(
    preprocess,
    batched=True,
    batch_size=512
)

# ==========================
# Data Collator
# ==========================

data_collator = DataCollatorForSeq2Seq(tokenizer, model=model)

# ==========================
# Training Arguments
# ==========================

output_dir = "./codet5_trained_prefix"

training_args = Seq2SeqTrainingArguments(
    output_dir=output_dir,
    overwrite_output_dir=True,
    save_strategy="steps",
    save_steps=2000,
    evaluation_strategy="no",
    logging_steps=100,
    per_device_train_batch_size=8,
    per_device_eval_batch_size=8,
    learning_rate=5e-5,
    warmup_steps=100,

    max_steps = args.max_steps,   # ✅ USE 8000
    # ❌ REMOVE num_train_epochs completely

    fp16=torch.cuda.is_available(),
    predict_with_generate=True,
    report_to="none",
)

# ==========================
# Trainer Setup
# ==========================

print("\n=== Initializing Trainer ===\n")

trainer = Seq2SeqTrainer(
    model=model,
    args=training_args,
    train_dataset=tokenized_train,
    eval_dataset=tokenized_valid,
    tokenizer=tokenizer,
    data_collator=data_collator,
)

# ==========================
# Training
# ==========================

print("\n=== Training Started ===\n")

trainer.train()

# ==========================
# Save Final Model
# ==========================

print("\n=== Saving Final Model ===\n")

save_path = "./codet5_trained_prefix/final_model"

trainer.save_model(save_path)
tokenizer.save_pretrained(save_path)

print("\n=== Training Complete! ===\n")
