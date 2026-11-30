# backend/schemas/response_schema.py

from typing import Any, Dict, List, Optional
from pydantic import BaseModel


class PromptResponse(BaseModel):
    id: Optional[int] = None
    original_prompt: str
    optimized_prompt: str
    domain: str
    detected_domain: str
    student_level: str
    output_style: str
    analysis: Dict[str, Any]
    optimized_analysis: Dict[str, Any]
    score: int
    original_score: int
    optimized_score: int
    improvement: int
    suggestions: List[str]


def create_response(
    original_prompt,
    optimized_prompt,
    domain,
    analysis,
    score,
    suggestions,
    **extra
):
    payload = {
        "original_prompt": original_prompt,
        "optimized_prompt": optimized_prompt,
        "domain": domain,
        "analysis": analysis,
        "score": score,
        "suggestions": suggestions,
    }
    payload.update(extra)
    return payload
