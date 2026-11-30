# backend/services/evaluation_service.py

from backend.core.evaluator import evaluate_prompt
from backend.core.scorer import calculate_score
from backend.core.analyzer import analyze_prompt


def evaluate_optimized_prompt(prompt):

    analysis = analyze_prompt(prompt)

    score = calculate_score(
        prompt,
        analysis
    )

    evaluation = evaluate_prompt(prompt)

    return {
        "quality_score": score,
        "analysis": analysis,
        "evaluation": evaluation
    }