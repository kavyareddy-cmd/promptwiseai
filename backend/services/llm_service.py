# backend/services/llm_service.py

import os


def generate_with_llm(prompt):

    api_key = os.getenv("OPENAI_API_KEY")

    if not api_key:

        return None

    # API integration can be added here.
    # Current project does not require an API key.

    return None


def is_llm_available():

    return bool(
        os.getenv("OPENAI_API_KEY")
    )