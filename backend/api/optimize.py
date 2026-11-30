# backend/api/optimize.py

from fastapi import APIRouter

from backend.core.analyzer import analyze_prompt
from backend.core.domain_detector import detect_domain
from backend.core.optimizer import get_display_domain, optimize_prompt
from backend.core.scorer import calculate_score
from backend.core.suggestions import generate_suggestions
from backend.database.history_service import save_history
from backend.schemas.prompt_schema import PromptRequest, PromptTextRequest
from backend.schemas.response_schema import PromptResponse

router = APIRouter(tags=["Optimization"])


@router.post("/optimize", response_model=PromptResponse)
def optimize(request: PromptRequest):
    """Analyze, score, and optimize a prompt for a target domain and student level."""
    original_prompt = request.prompt
    detected_domain = detect_domain(original_prompt)

    if request.domain.strip().lower() in ("auto", "auto-detect"):
        resolved_domain = detected_domain
    else:
        resolved_domain = get_display_domain(request.domain)

    original_analysis = analyze_prompt(original_prompt)
    original_score = calculate_score(original_prompt, original_analysis)

    optimized_prompt = optimize_prompt(
        original_prompt,
        domain=resolved_domain,
        student_level=request.student_level,
        output_style=request.output_style
    )

    optimized_analysis = analyze_prompt(optimized_prompt)
    optimized_score = calculate_score(optimized_prompt, optimized_analysis)
    improvement = max(0, optimized_score - original_score)

    suggestions = generate_suggestions(
        original_prompt,
        analysis=original_analysis,
        domain=resolved_domain
    )

    record_id = None
    if request.save_to_history:
        record_id = save_history(
            original_prompt=original_prompt,
            optimized_prompt=optimized_prompt,
            domain=resolved_domain,
            score=optimized_score,
            original_score=original_score,
            analysis=original_analysis,
            suggestions=suggestions
        )

    return PromptResponse(
        id=record_id,
        original_prompt=original_prompt,
        optimized_prompt=optimized_prompt,
        domain=resolved_domain,
        detected_domain=detected_domain,
        student_level=request.student_level,
        output_style=request.output_style,
        analysis=original_analysis,
        optimized_analysis=optimized_analysis,
        score=optimized_score,
        original_score=original_score,
        optimized_score=optimized_score,
        improvement=improvement,
        suggestions=suggestions
    )


@router.post("/detect-domain")
def detect_prompt_domain(request: PromptTextRequest):
    """Detect the most likely subject domain for a given prompt."""
    return {
        "prompt": request.prompt,
        "detected_domain": detect_domain(request.prompt)
    }
