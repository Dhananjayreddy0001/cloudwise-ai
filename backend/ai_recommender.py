
import os
from dotenv import load_dotenv
from google import genai

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    raise RuntimeError("GEMINI_API_KEY not found in .env file")

client = genai.Client(api_key=API_KEY)

MODEL_NAME = "gemini-3.8-flash"


def generate_recommendations(analysis_data):
    prompt = f"""
You are CloudWise AI, an expert cloud cost optimisation assistant.

Analyse the following AWS billing summary:

{analysis_data}

Provide a practical report with these sections:

1. Executive Summary
2. Highest Spending Services
3. Potential Cost Anomalies
4. Cost Optimisation Recommendations
5. Priority Actions

Rules:
- Use the actual costs provided.
- Give practical AWS recommendations.
- Do not claim that high spending automatically means waste.
- Do not invent resource utilisation data.
- Explain that recommendations need verification before implementation.
- Keep the report concise and useful for a startup engineering team.
- All costs are in USD.

Return readable Markdown.
"""

    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=prompt
    )

    if not response.text:
        raise ValueError("Gemini returned an empty response.")

    return response.text
