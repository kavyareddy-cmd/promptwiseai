# training/train.py

import os
import json

from datasets import Dataset
from transformers import (
    AutoTokenizer,
    AutoModelForSeq2SeqLM,
    Trainer,
    TrainingArguments
)


MODEL_NAME = "google/flan-t5-small"

DATA_PATH = "datasets/prism/processed.jsonl"

OUTPUT_DIR = "models/prompt_optimizer"


def load_dataset():

    records = []

    with open(
        DATA_PATH,
        "r",
        encoding="utf-8"
    ) as file:

        for line in file:

            records.append(
                json.loads(line)
            )

    return Dataset.from_list(records)


def main():

    dataset = load_dataset()

    tokenizer = AutoTokenizer.from_pretrained(
        MODEL_NAME
    )

    model = AutoModelForSeq2SeqLM.from_pretrained(
        MODEL_NAME
    )

    def preprocess(batch):

        inputs = [
            "Optimize this prompt: " + text
            for text in batch["input"]
        ]

        targets = batch["target"]

        model_inputs = tokenizer(
            inputs,
            max_length=256,
            truncation=True
        )

        labels = tokenizer(
            text_target=targets,
            max_length=256,
            truncation=True
        )

        model_inputs["labels"] = labels["input_ids"]

        return model_inputs

    tokenized_dataset = dataset.map(
        preprocess,
        batched=True,
        remove_columns=dataset.column_names
    )

    training_args = TrainingArguments(
        output_dir=OUTPUT_DIR,
        num_train_epochs=3,
        per_device_train_batch_size=4,
        learning_rate=5e-5,
        save_strategy="epoch",
        logging_steps=20,
        report_to="none"
    )

    trainer = Trainer(
        model=model,
        args=training_args,
        train_dataset=tokenized_dataset
    )

    trainer.train()

    trainer.save_model(OUTPUT_DIR)

    tokenizer.save_pretrained(OUTPUT_DIR)

    print("Training completed successfully!")


if __name__ == "__main__":
    main()