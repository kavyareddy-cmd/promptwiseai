# tests/test_domains.py

from backend.core.domain_detector import detect_domain


def test_detect_education():
    result = detect_domain(
        "Explain the lesson to a student for exam preparation"
    )
    assert result == "Education"


def test_detect_coding():
    result = detect_domain(
        "Write a Python program using functions"
    )
    assert result == "Coding"


def test_detect_ai_ml():
    result = detect_domain(
        "Explain neural networks and machine learning"
    )
    assert result == "AI/ML"


def test_detect_business():
    result = detect_domain(
        "Create a marketing strategy for a startup"
    )
    assert result == "Business"


def test_detect_research():
    result = detect_domain(
        "Conduct a research literature review"
    )
    assert result == "Research"


def test_detect_general():
    result = detect_domain(
        "Tell me about beautiful places"
    )
    assert result == "General"


def test_word_boundary_prevents_ai_substring_false_positive():
    # "explain" contains "ai" as substring, should NOT classify as AI/ML
    result = detect_domain("Explain the solar system")
    assert result == "General"
