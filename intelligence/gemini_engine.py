
"""
DIVE - Gemini Intelligence Engine
Version 0.1.0
"""

from google import genai
import os


def get_gemini_response(prompt):
    """Send a prompt to Gemini and return its response."""

    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise ValueError("GEMINI_API_KEY is not configured.")

    client = genai.Client(api_key=api_key)

    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt
    )

    return response.text
