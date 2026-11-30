# backend/core/optimizer.py

from backend.services.retrieval_service import retrieve_examples

DOMAIN_ROLES = {
    "education": "an experienced, patient academic tutor who explains concepts clearly to students",
    "coding": "a senior software engineer and coding mentor",
    "ai_ml": "an AI and machine learning educator and practitioner",
    "business": "a strategic business analyst and startup mentor",
    "research": "an academic research advisor and methodology specialist",
    "general": "a clear, structured, and helpful subject-matter expert"
}

DOMAIN_GUIDELINES = {
    "education": [
        "Tailor the explanation to the student's learning level using plain, accessible language.",
        "Build from foundational intuition to core concepts step by step.",
        "Include relatable real-world examples and common mistakes to avoid.",
        "Highlight key terms and end with a quick revision summary or practice check."
    ],
    "coding": [
        "Use the programming language specified in the task (or clearly state a clean default if none was specified).",
        "Explain the problem-solving approach before showing clean, well-commented code.",
        "Walk through the logic step by step with sample input and expected output.",
        "Cover edge cases, error handling, and time/space complexity."
    ],
    "ai_ml": [
        "Start with clear intuition and a formal problem definition.",
        "Explain the relevant algorithms, models, or architectures without unnecessary jargon.",
        "Include dataset/preprocessing considerations, evaluation metrics, and practical applications.",
        "Provide a concise worked example or pseudocode/implementation outline if helpful."
    ],
    "business": [
        "Clarify the core business objective and target audience/customers.",
        "Analyze the market/situation, key strategies, and actionable steps.",
        "Include measurable outcomes/KPIs, practical recommendations, and key risks or trade-offs."
    ],
    "research": [
        "Frame a clear problem statement, research objectives, and academic context.",
        "Outline a sound methodology, evidence criteria, and structured analytical approach.",
        "Discuss expected insights, limitations, and open questions without inventing citations or fake findings."
    ],
    "general": [
        "Address the core request directly with clear, unambiguous language.",
        "Organize information logically from overview to supporting details.",
        "Include relevant real-world examples and actionable takeaways."
    ]
}

DOMAIN_OUTPUT_FORMATS = {
    "education": (
        "1. Simple Overview\n"
        "2. Step-by-Step Explanation\n"
        "3. Key Concepts & Definitions\n"
        "4. Real-World Examples\n"
        "5. Quick Revision Summary (3-5 bullet takeaways)"
    ),
    "coding": (
        "1. Problem Breakdown & Approach\n"
        "2. Clean, Commented Code\n"
        "3. Step-by-Step Code Walkthrough\n"
        "4. Sample Input & Output\n"
        "5. Edge Cases & Complexity Analysis"
    ),
    "ai_ml": (
        "1. Problem Definition & Intuition\n"
        "2. Core Concepts & How It Works\n"
        "3. Model / Algorithm & Workflow\n"
        "4. Evaluation Metrics & Trade-offs\n"
        "5. Real-World Applications"
    ),
    "business": (
        "1. Core Objective & Audience\n"
        "2. Situation Analysis\n"
        "3. Recommended Strategy & Action Plan\n"
        "4. Success Metrics\n"
        "5. Risks & Mitigations"
    ),
    "research": (
        "1. Background & Problem Statement\n"
        "2. Research Objectives\n"
        "3. Proposed Methodology\n"
        "4. Analytical Framework & Expected Insights\n"
        "5. Limitations & Next Steps"
    ),
    "general": (
        "1. Direct Answer\n"
        "2. Structured Explanation\n"
        "3. Practical Examples\n"
        "4. Key Takeaways"
    )
}

SUPPORTED_DOMAINS = [
    "education",
    "coding",
    "ai_ml",
    "business",
    "research",
    "general"
]

DISPLAY_DOMAIN_NAMES = {
    "education": "Education",
    "coding": "Coding",
    "ai_ml": "AI/ML",
    "business": "Business",
    "research": "Research",
    "general": "General"
}

LEVEL_NOTES = {
    "Beginner": "Assume zero prior background; define every technical term simply and use everyday analogies.",
    "Intermediate": "Assume foundational familiarity; balance clear explanations with deeper mechanisms and practical details.",
    "Advanced": "Provide rigorous technical depth, nuances, trade-offs, and advanced edge cases.",
    "Exam Prep": "Focus on high-yield definitions, clear comparisons, diagrams/mnemonics in text, and likely exam questions."
}

STYLE_NOTES = {
    "Step-by-step Guide": "Present the response as numbered, sequential steps that build logically.",
    "Bullet Revision Notes": "Use concise headings and scannable bullet points optimized for fast studying.",
    "Examples & Practice": "Prioritize worked examples, analogies, and 2-3 self-test practice questions at the end.",
    "Code + Walkthrough": "Include runnable code snippets paired with line-by-line explanations."
}


def normalize_domain(domain):
    """Normalize domain name and handle aliases or unknown domains."""
    if not domain:
        return "general"

    cleaned = domain.strip().lower()
    aliases = {
        "educational": "education",
        "study": "education",
        "programming": "coding",
        "software development": "coding",
        "ai/ml": "ai_ml",
        "ai & ml": "ai_ml",
        "machine learning": "ai_ml",
        "artificial intelligence": "ai_ml",
        "business & marketing": "business",
        "research & academic": "research"
    }
    cleaned = aliases.get(cleaned, cleaned)
    if cleaned not in SUPPORTED_DOMAINS:
        return "general"
    return cleaned


def get_display_domain(domain):
    """Return canonical UI display label for a domain string."""
    return DISPLAY_DOMAIN_NAMES[normalize_domain(domain)]


def optimize_prompt(
    prompt,
    domain="general",
    student_level="Intermediate",
    output_style="Step-by-step Guide"
):
    """
    Transform a rough user prompt into a clear, ready-to-paste,
    domain-tailored prompt for an AI assistant.
    """
    if not prompt or not prompt.strip():
        return ""

    selected_domain = normalize_domain(domain)
    display_domain = DISPLAY_DOMAIN_NAMES[selected_domain]
    role = DOMAIN_ROLES[selected_domain]
    guidelines = DOMAIN_GUIDELINES[selected_domain]
    output_format = DOMAIN_OUTPUT_FORMATS[selected_domain]

    level_note = LEVEL_NOTES.get(student_level, LEVEL_NOTES["Intermediate"])
    style_note = STYLE_NOTES.get(output_style, STYLE_NOTES["Step-by-step Guide"])

    # Enrich with retrieved guidance from local domain dataset when relevant
    retrieved = retrieve_examples(prompt.strip(), display_domain)
    extra_guidance_lines = []
    for item in retrieved[:1]:
        guidance = item.get("guidance", "").strip()
        if guidance:
            extra_guidance_lines.append(f"- Domain focus: {guidance}")

    guidelines_block = "\n".join(f"- {g}" for g in guidelines)
    if extra_guidance_lines:
        guidelines_block += "\n" + "\n".join(extra_guidance_lines)

    optimized_prompt = f"""# ROLE
Act as {role}.

# TASK
{prompt.strip()}

# CONTEXT & AUDIENCE
- Domain: {display_domain}
- Audience Level: {student_level} — {level_note}
- Preferred Style: {output_style} — {style_note}

# REQUIREMENTS
{guidelines_block}
- Keep the response accurate, well-structured, and directly focused on the task.

# EXPECTED OUTPUT FORMAT
{output_format}"""

    return optimized_prompt.strip()
