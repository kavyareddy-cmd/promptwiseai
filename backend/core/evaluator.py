# backend/core/evaluator.py

def evaluate_prompt(prompt):

    prompt_lower = prompt.lower()

    checks = {

        "Task Defined": any(word in prompt_lower for word in [
            "task", "explain", "describe", "create",
            "analyze", "write", "develop"
        ]),

        "Instructions Available": any(word in prompt_lower for word in [
            "instructions", "requirements", "include",
            "provide", "describe"
        ]),

        "Output Structure": any(word in prompt_lower for word in [
            "headings", "format", "bullet", "steps",
            "table", "structured"
        ]),

        "Specificity": len(prompt.split()) >= 15,

        "Context Provided": any(word in prompt_lower for word in [
            "domain", "audience", "student", "professional",
            "beginner", "context"
        ])
    }

    passed = sum(checks.values())

    total = len(checks)

    percentage = (passed / total) * 100

    return {
        "checks": checks,
        "passed": passed,
        "total": total,
        "evaluation_score": round(percentage, 2)
    }