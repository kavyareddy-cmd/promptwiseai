# backend/core/analyzer.py

import re


ACTION_VERBS = [
    "explain", "describe", "compare", "analyze", "summarize",
    "write", "create", "develop", "build", "design", "solve",
    "teach", "implement", "outline", "evaluate", "debug"
]

DETAIL_WORDS = [
    "example", "examples", "step", "steps", "with", "using",
    "including", "difference", "advantages", "disadvantages",
    "application", "applications", "real-world", "beginner",
    "advanced", "constraint", "constraints", "format", "table", "bullet"
]

EXAMPLE_CUES = ["example", "examples", "sample", "case study", "demo"]

TONE_DEPTH_CUES = [
    "simple", "detailed", "step-by-step", "beginner",
    "intermediate", "advanced", "concise", "exam", "student"
]


def _has_any_word(text_lower, words):
    return any(re.search(rf"\b{re.escape(word)}\b", text_lower) for word in words)


def analyze_prompt(prompt):
    """Analyze prompt clarity, specificity, completeness, and structure."""
    prompt = (prompt or "").strip()
    prompt_lower = prompt.lower()
    words = prompt.split()
    word_count = len(words)

    # -------------------- CLARITY --------------------
    clarity = 25 if word_count > 0 else 0
    if word_count >= 4:
        clarity += 20
    if word_count >= 8:
        clarity += 15
    if _has_any_word(prompt_lower, ACTION_VERBS):
        clarity += 25
    if prompt.endswith("?") or "\n" in prompt:
        clarity += 10
    if word_count >= 15:
        clarity += 5
    clarity = min(clarity, 100)

    # -------------------- SPECIFICITY --------------------
    specificity = 20 if word_count > 0 else 0
    matched_details = sum(
        1 for word in DETAIL_WORDS
        if re.search(rf"\b{re.escape(word)}\b", prompt_lower)
    )
    specificity += matched_details * 12
    if word_count >= 12:
        specificity += 10
    if re.search(r"\d+", prompt):
        specificity += 10
    specificity = min(specificity, 100)

    # -------------------- COMPLETENESS --------------------
    completeness = 20 if word_count > 0 else 0
    if word_count >= 5:
        completeness += 15
    if word_count >= 10:
        completeness += 15
    if _has_any_word(prompt_lower, EXAMPLE_CUES):
        completeness += 20
    if _has_any_word(prompt_lower, TONE_DEPTH_CUES):
        completeness += 15
    if _has_any_word(prompt_lower, ["format", "bullet", "bullets", "table", "headings", "steps", "list"]):
        completeness += 15
    completeness = min(completeness, 100)

    # -------------------- STRUCTURE --------------------
    if word_count == 0:
        structure = "Empty - No prompt provided"
    elif word_count < 5:
        structure = "Poor - Very short prompt"
    elif word_count < 10:
        structure = "Basic - Needs more details"
    elif "\n" in prompt or re.search(r"\b(and|with|including|using)\b", prompt_lower):
        structure = "Good - Reasonably structured"
    else:
        structure = "Moderate - Some instructions present"

    return {
        "clarity": clarity,
        "specificity": specificity,
        "completeness": completeness,
        "structure": structure,
        "word_count": word_count
    }
