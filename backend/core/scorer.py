# backend/core/scorer.py

from backend.core.analyzer import analyze_prompt


def calculate_score(prompt, analysis=None):
    """Calculate a 0-100 quality score using weighted analysis metrics."""
    if not prompt or not prompt.strip():
        return 0

    if analysis is None:
        analysis = analyze_prompt(prompt)

    clarity = analysis.get("clarity", 0)
    specificity = analysis.get("specificity", 0)
    completeness = analysis.get("completeness", 0)

    score = (
        clarity * 0.30
        + specificity * 0.35
        + completeness * 0.35
    )

    return max(0, min(100, round(score)))
