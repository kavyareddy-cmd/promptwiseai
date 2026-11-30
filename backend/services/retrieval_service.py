# backend/services/retrieval_service.py

import json
import os
import re

BASE_DIR = os.path.dirname(
    os.path.dirname(
        os.path.dirname(os.path.abspath(__file__))
    )
)

DATASET_DIR = os.path.join(
    BASE_DIR,
    "datasets"
)

DOMAIN_FILES = {
    "Education": "education.json",
    "Coding": "coding.json",
    "AI/ML": "ai_ml.json",
    "Business": "business.json",
    "Research": "research.json",
    "General": "general.json"
}

STOP_WORDS = {"a", "an", "the", "to", "of", "in", "on", "for", "and", "or", "is", "are", "about"}


def _tokenize(text):
    tokens = set(re.findall(r"[a-z0-9_+#]+", (text or "").lower()))
    return tokens - STOP_WORDS


def load_domain_data(domain):
    """Load domain guidance examples from datasets/<domain>.json."""
    filename = DOMAIN_FILES.get(domain, "general.json")
    filepath = os.path.join(DATASET_DIR, filename)

    if not os.path.exists(filepath):
        return []

    try:
        with open(filepath, "r", encoding="utf-8") as file:
            data = json.load(file)
        return data if isinstance(data, list) else []
    except (json.JSONDecodeError, OSError):
        return []


def retrieve_examples(prompt, domain):
    """Retrieve up to 3 relevant domain guidance items by token overlap."""
    dataset = load_domain_data(domain)
    prompt_words = _tokenize(prompt)
    if not prompt_words:
        return []

    results = []
    for item in dataset:
        text = f"{item.get('input', '')} {item.get('guidance', '')}"
        item_words = _tokenize(text)
        common_words = prompt_words.intersection(item_words)

        if common_words:
            results.append({
                "input": item.get("input", ""),
                "guidance": item.get("guidance", ""),
                "similarity": len(common_words)
            })

    results.sort(key=lambda x: x["similarity"], reverse=True)
    return results[:3]
