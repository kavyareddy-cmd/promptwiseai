# backend/schemas/prompt_schema.py

from typing import Literal
from pydantic import BaseModel, Field, field_validator

SUPPORTED_DOMAINS = [
    "General",
    "Education",
    "Coding",
    "AI/ML",
    "Business",
    "Research"
]


class PromptRequest(BaseModel):
    prompt: str = Field(..., description="Original user prompt to optimize")
    domain: str = Field(default="General", description="Target domain or 'Auto'")
    student_level: Literal["Beginner", "Intermediate", "Advanced", "Exam Prep"] = Field(
        default="Intermediate",
        description="Target learning/detail level"
    )
    output_style: Literal[
        "Step-by-step Guide",
        "Bullet Revision Notes",
        "Examples & Practice",
        "Code + Walkthrough"
    ] = Field(
        default="Step-by-step Guide",
        description="Preferred output structure"
    )
    save_to_history: bool = Field(default=True, description="Whether to persist in history")

    @field_validator("prompt")
    @classmethod
    def prompt_must_not_be_blank(cls, value: str) -> str:
        if not value or not value.strip():
            raise ValueError("Prompt cannot be empty or whitespace only.")
        return value.strip()


class PromptTextRequest(BaseModel):
    prompt: str = Field(..., description="Prompt text to analyze or detect domain for")

    @field_validator("prompt")
    @classmethod
    def prompt_must_not_be_blank(cls, value: str) -> str:
        if not value or not value.strip():
            raise ValueError("Prompt cannot be empty or whitespace only.")
        return value.strip()


def validate_prompt(prompt, domain):
    """Legacy helper retained for unit validation checks."""
    errors = []
    if not prompt or not prompt.strip():
        errors.append("Prompt cannot be empty.")
    if domain not in SUPPORTED_DOMAINS:
        errors.append("Invalid domain selected.")
    return errors
