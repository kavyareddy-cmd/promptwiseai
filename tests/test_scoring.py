# tests/test_scoring.py

from backend.core.analyzer import analyze_prompt
from backend.core.scorer import calculate_score
from backend.core.suggestions import generate_suggestions


def test_score_is_between_zero_and_hundred():
    prompt = (
        "Explain machine learning with examples "
        "and applications using simple English."
    )
    analysis = analyze_prompt(prompt)
    score = calculate_score(prompt, analysis)

    assert 0 <= score <= 100


def test_score_is_numeric():
    prompt = "Explain artificial intelligence."
    analysis = analyze_prompt(prompt)
    score = calculate_score(prompt, analysis)

    assert isinstance(score, (int, float))


def test_weak_vs_strong_prompt_differentiation():
    weak_score = calculate_score("hi")
    strong_score = calculate_score(
        "Explain binary search in Python for a beginner student with step-by-step examples, "
        "edge cases, and a comparison table of time complexity."
    )
    assert weak_score < strong_score


def test_domain_specific_suggestions_generated():
    coding_sugs = generate_suggestions("write a sort function", domain="Coding")
    assert any("programming language" in s.lower() for s in coding_sugs)
