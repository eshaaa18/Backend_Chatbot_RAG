
from google import genai
import os
from dotenv import load_dotenv
import json
import asyncio

load_dotenv()

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))


def _call_gemini(prompt: str):
    response = client.models.generate_content(
        model="gemini-flash-lite-latest",
        contents=prompt
    )
    return response.text


async def extract_questions_ai(text: str):
    prompt = f"""
You are an expert at reading exam papers.

Extract ALL questions from the text.

Rules:
- Return ONLY JSON
- No explanation
- Format:
[
  {{"id": "Q1(a)", "question": "..."}},
  {{"id": "Q2", "question": "..."}}
]

Instructions:
- Identify question numbers correctly
- Clean text (remove garbage, headers)
- Keep questions short and clear
- Support formats like:
  Q1(a), 1(a), Q2, 2., etc.

TEXT:
{text[:12000]}
"""

    response = await asyncio.to_thread(_call_gemini, prompt)

    try:
        return json.loads(response)
    except:
        return []

