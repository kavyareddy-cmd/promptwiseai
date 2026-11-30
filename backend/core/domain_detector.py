# backend/core/domain_detector.py

import re

DOMAIN_KEYWORDS = {
    "Education": [
        "student", "teacher", "exam", "study", "lesson",
        "school", "college", "subject", "notes", "syllabus",
        "learning", "homework", "assignment", "quiz", "revision",
        "chapter", "semester", "classroom", "tutor"
    ],
    "Coding": [
        "python", "java", "javascript", "typescript", "c++", "code",
        "program", "programming", "debug", "error", "function", "class",
        "algorithm", "compiler", "software", "api", "sql", "bug", "html", "css",
        "binary search", "recursion", "data structure", "database", "git"
    ],
    "AI/ML": [
        "ai", "artificial intelligence", "machine learning",
        "deep learning", "neural network", "neural networks", "dataset",
        "model", "training", "prediction", "nlp", "transformer",
        "classification", "regression", "llm", "prompt"
    ],
    "Business": [
        "business", "marketing", "customer", "sales",
        "company", "product", "strategy", "management",
        "finance", "profit", "startup", "market", "pitch", "revenue"
    ],
    "Research": [
        "research", "paper", "literature", "experiment",
        "hypothesis", "methodology", "analysis",
        "scientific", "findings", "journal", "citation", "thesis"
    ]
}


def detect_domain(prompt):
    """Detect the best matching domain using whole-word keyword matching."""
    if not prompt or not prompt.strip():
        return "General"

    prompt_lower = prompt.lower()
    scores = {}

    for domain, keywords in DOMAIN_KEYWORDS.items():
        score = 0
        for keyword in keywords:
            pattern = rf"\b{re.escape(keyword)}\b"
            if re.search(pattern, prompt_lower):
                score += 2 if " " in keyword else 1
        scores[domain] = score

    best_domain = max(scores, key=scores.get)
    if scores[best_domain] == 0:
        return "General"

    return best_domain
