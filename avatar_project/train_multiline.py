from datasets import load_dataset
from transformers import AutoTokenizer, AutoModelForSeq2SeqLM, Trainer, TrainingArguments

MODEL_NAME = "./codet5_trained_prefix/final_model"

dataset = load_dataset("json", data_files="train_multiline.jsonl")

tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)

def preprocess(example):
    inputs = tokenizer(example["input"], truncation=True, padding="max_length", max_length=256)
    outputs = tokenizer(example["output"], truncation=True, padding="max_length", max_length=256)
    inputs["labels"] = outputs["input_ids"]
    return inputs

dataset = dataset.map(preprocess)

model = AutoModelForSeq2SeqLM.from_pretrained(MODEL_NAME)

training_args = TrainingArguments(
    output_dir="./trained_multiline_model",
    per_device_train_batch_size=2,
    num_train_epochs=3,
    logging_steps=1,
    save_steps=50,
    save_total_limit=1
)

trainer = Trainer(
    model=model,
    args=training_args,
    train_dataset=dataset["train"]
)

trainer.train()

model.save_pretrained("./trained_multiline_model")
tokenizer.save_pretrained("./trained_multiline_model")
