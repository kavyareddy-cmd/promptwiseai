# backend/core/similarity.py

from difflib import SequenceMatcher


def calculate_similarity(original, optimized):

    original = original.lower().strip()

    optimized = optimized.lower().strip()

    similarity = SequenceMatcher(
        None,
        original,
        optimized
    ).ratio()

    return round(similarity * 100, 2)


def compare_prompts(original, optimized):

    similarity = calculate_similarity(
        original,
        optimized
    )

    return {
        "similarity_percentage": similarity,
        "original_length": len(original.split()),
        "optimized_length": len(optimized.split()),
        "improved_length": (
            len(optimized.split()) - len(original.split())
        )
    }