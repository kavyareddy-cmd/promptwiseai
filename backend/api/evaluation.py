# backend/api/evaluation.py

from fastapi import APIRouter

from backend.core.similarity import compare_prompts
from backend.schemas.prompt_schema import PromptTextRequest
from backend.services.evaluation_service import evaluate_optimized_prompt

router = APIRouter(tags=["Evaluation"])


@router.post("/evaluate")
def evaluate_endpoint(request: PromptTextRequest):
    """Evaluate a prompt against structural quality checks."""
    return evaluate_optimized_prompt(request.prompt)


def evaluation_api(prompt):
    """Direct function wrapper for programmatic evaluation."""
    return evaluate_optimized_prompt(prompt)


def compare_api(original, optimized):
    """Compare original and optimized prompts."""
    return compare_prompts(original, optimized)
