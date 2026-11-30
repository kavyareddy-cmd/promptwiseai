# backend/core/suggestions.py

import re

DOMAIN_ALIAS_MAP = {
    "general": "General",
    "education": "Education",
    "educational": "Education",
    "study": "Education",
    "coding": "Coding",
    "programming": "Coding",
    "software development": "Coding",
    "ai/ml": "AI/ML",
    "ai_ml": "AI/ML",
    "ai & ml": "AI/ML",
    "machine learning": "AI/ML",
    "artificial intelligence": "AI/ML",
    "business": "Business",
    "business & marketing": "Business",
    "research": "Research",
    "research & academic": "Research",
}


def _has_any(text_lower, keywords):
    return any(re.search(rf"\b{re.escape(w)}\b", text_lower) for w in keywords)


def generate_suggestions(prompt, analysis=None, domain="General"):
    """Generate actionable, domain-aware improvement suggestions for students."""
    prompt = (prompt or "").strip()
    if not prompt:
        return ["Enter a prompt topic or question to receive tailored suggestions."]

    suggestions = []
    prompt_lower = prompt.lower()
    canonical_domain = DOMAIN_ALIAS_MAP.get((domain or "General").strip().lower(), "General")

    if len(prompt.split()) < 6:
        suggestions.append(
            "Add more context (e.g., what you already know or the specific subtopic) so the AI gives a focused answer."
        )

    if not _has_any(prompt_lower, ["example", "examples", "sample", "real-world"]):
        suggestions.append(
            "Ask for concrete examples or analogies to make tricky concepts easier to remember."
        )

    format_keywords = [
        "table", "bullet", "bullets", "list", "paragraph",
        "format", "headings", "steps", "step-by-step", "summary"
    ]
    if not _has_any(prompt_lower, format_keywords):
        suggestions.append(
            "Specify the expected output format, such as headings, bullet points, a comparison table, or step-by-step guide."
        )

    audience_keywords = [
        "student", "beginner", "intermediate", "expert", "professional",
        "children", "developer", "teacher", "college", "undergrad", "exam"
    ]
    if not _has_any(prompt_lower, audience_keywords):
        suggestions.append(
            "Mention your learning level (e.g., beginner, high school, undergrad, or exam prep) for the right depth."
        )

    scope_keywords = [
        "advantages", "disadvantages", "applications", "types",
        "steps", "comparison", "include", "difference", "pros", "cons"
    ]
    if not _has_any(prompt_lower, scope_keywords):
        suggestions.append(
            "List key subtopics you want covered (e.g., definition, key points, pros/cons, and real-world uses)."
        )

    if canonical_domain == "Education":
        suggestions.append(
            "Specify your academic level and whether you want exam-ready revision notes, flashcards, or a full walkthrough."
        )
    elif canonical_domain == "Coding":
        suggestions.append(
            "Specify the programming language, sample input/output, constraints, and whether you want time/space complexity."
        )
    elif canonical_domain == "AI/ML":
        suggestions.append(
            "Mention whether you need intuition first, mathematical equations, Python/PyTorch code, or evaluation metrics."
        )
    elif canonical_domain == "Business":
        suggestions.append(
            "Include target customers, budget/stage constraints, and measurable success metrics."
        )
    elif canonical_domain == "Research":
        suggestions.append(
            "Specify your research question, methodology, scope, and ask the AI to avoid fabricating citations."
        )

    if not suggestions:
        suggestions.append(
            "Your prompt is already well-structured! Consider adding constraints like word count or a quick self-check quiz."
        )

    return suggestions
