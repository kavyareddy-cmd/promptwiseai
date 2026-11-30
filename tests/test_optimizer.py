# tests/test_optimizer.py

from backend.core.optimizer import optimize_prompt
from backend.core.prompt_builder import build_prompt
from backend.services.retrieval_service import retrieve_examples


def test_optimizer_returns_prompt():
    prompt = "Explain AI"
    result = optimize_prompt(prompt, domain="AI/ML")

    assert isinstance(result, str)
    assert len(result) > len(prompt)


def test_optimizer_preserves_original_topic():
    prompt = "Explain machine learning"
    result = optimize_prompt(prompt, domain="AI/ML")

    assert "machine learning" in result.lower()


def test_optimizer_empty_prompt():
    result = optimize_prompt("", domain="General")
    assert result == ""


def test_optimizer_respects_student_level_and_style():
    result = optimize_prompt(
        "Explain recursion",
        domain="Coding",
        student_level="Beginner",
        output_style="Code + Walkthrough"
    )
    assert "Beginner" in result
    assert "Code + Walkthrough" in result


def test_prompt_builder_normalizes_ai_ml():
    built = build_prompt("Explain neural networks", "AI/ML")
    assert "artificial intelligence, machine learning" in built


def test_retrieval_service_returns_coding_and_aiml_guidance():
    coding_hits = retrieve_examples("Write a python function", "Coding")
    aiml_hits = retrieve_examples("Explain neural networks", "AI/ML")
    assert len(coding_hits) > 0
    assert len(aiml_hits) > 0
