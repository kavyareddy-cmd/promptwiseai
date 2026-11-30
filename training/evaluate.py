# training/evaluate.py

import json
import os

from backend.core.analyzer import analyze_prompt
from backend.core.scorer import calculate_score
from backend.core.similarity import calculate_similarity


DATA_PATH = "datasets/prism/processed.jsonl"


def load_records():

    records = []

    if not os.path.exists(DATA_PATH):

        print("Dataset not found.")

        return records

    with open(DATA_PATH, "r", encoding="utf-8") as file:

        for line in file:

            records.append(
                json.loads(line)
            )

    return records


def evaluate_dataset():

    records = load_records()

    if not records:

        return

    total_score = 0

    total_similarity = 0

    for record in records:

        original = record["input"]

        target = record["target"]

        analysis = analyze_prompt(target)

        score = calculate_score(
            target,
            analysis
        )

        similarity = calculate_similarity(
            original,
            target
        )

        total_score += score

        total_similarity += similarity

    count = len(records)

    print("Total records:", count)

    print(
        "Average quality score:",
        round(total_score / count, 2)
    )

    print(
        "Average similarity:",
        round(total_similarity / count, 2)
    )


if __name__ == "__main__":
    evaluate_dataset()