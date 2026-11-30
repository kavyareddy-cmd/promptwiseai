# backend/core/prompt_builder.py

from backend.core.optimizer import normalize_domain

DOMAIN_INSTRUCTIONS = {
    "education": """
    Focus on student learning, simple explanations,
    step-by-step teaching, examples, key concepts,
    and revision-friendly structure.
    """,

    "coding": """
    Focus on programming language, code implementation,
    debugging, code examples, logic, explanation,
    edge cases, and expected output.
    """,

    "ai_ml": """
    Focus on artificial intelligence, machine learning,
    algorithms, datasets, model selection, training,
    evaluation metrics, and real-world applications.
    """,

    "business": """
    Focus on business objectives, target audience,
    strategy, market analysis, practical recommendations,
    risks, and measurable outcomes.
    """,

    "research": """
    Focus on research objectives, problem statement,
    methodology, literature context, analysis,
    evidence, limitations, and structured findings.
    """,

    "general": """
    Focus on clarity, context, specificity,
    relevant details, logical structure,
    and the expected output.
    """
}


def build_prompt(original_prompt, domain):
    """Build a structured meta-prompt for LLM-based prompt rewriting."""
    normalized = normalize_domain(domain)
    instructions = DOMAIN_INSTRUCTIONS.get(
        normalized,
        DOMAIN_INSTRUCTIONS["general"]
    )

    return f"""
You are an intelligent prompt optimization system.

Your task is to rewrite the user's prompt.
Do not answer the user's original question.

Selected Domain: {domain}

Domain-Specific Instructions:
{instructions.strip()}

Original Prompt:
{original_prompt}

Create an improved prompt that:
1. Clearly defines the task.
2. Adds relevant context.
3. Includes domain-specific requirements.
4. Specifies the expected output format.
5. Removes ambiguity.
6. Avoids adding irrelevant content.

Return only the optimized prompt.
""".strip()
