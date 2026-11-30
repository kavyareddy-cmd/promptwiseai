# training/preprocess.py

import json
import os
import argparse


def load_json_file(filepath):

    with open(filepath, "r", encoding="utf-8") as file:

        return json.load(file)


def preprocess_records(
    records,
    input_column="prompt",
    target_column="optimized_prompt"
):

    processed = []

    for record in records:

        original = record.get(input_column, "")
        target = record.get(target_column, "")

        if not original or not target:
            continue

        processed.append({
            "input": original.strip(),
            "target": target.strip()
        })

    return processed


def save_jsonl(records, output_path):

    os.makedirs(
        os.path.dirname(output_path),
        exist_ok=True
    )

    with open(output_path, "w", encoding="utf-8") as file:

        for record in records:

            file.write(
                json.dumps(
                    record,
                    ensure_ascii=False
                ) + "\n"
            )


def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--input",
        required=True,
        help="Input JSON dataset file"
    )

    parser.add_argument(
        "--output",
        default="datasets/prism/processed.jsonl"
    )

    parser.add_argument(
        "--input-column",
        default="prompt"
    )

    parser.add_argument(
        "--target-column",
        default="optimized_prompt"
    )

    args = parser.parse_args()

    records = load_json_file(args.input)

    if isinstance(records, dict):

        records = records.get(
            "data",
            records.get("train", [])
        )

    processed = preprocess_records(
        records,
        input_column=args.input_column,
        target_column=args.target_column
    )

    save_jsonl(
        processed,
        args.output
    )

    print("Preprocessing completed.")
    print("Records:", len(processed))
    print("Output:", args.output)


if __name__ == "__main__":
    main()