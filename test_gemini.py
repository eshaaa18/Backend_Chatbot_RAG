
from google import genai
import os
import time
from dotenv import load_dotenv

# Load env variables
load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

print("API KEY LOADED:", "YES" if api_key else "NO")

# Initialize client
client = genai.Client(api_key=api_key)


def call_gemini(prompt: str):
    # retry logic (handles 429/503)
    for i in range(3):
        try:
            response = client.models.generate_content(
                model="gemini-flash-lite-latest",
                contents=prompt
            )
            return response.text
        except Exception as e:
            print(f"Retry {i+1} due to error:", e)
            time.sleep(2)

    return "❌ Model busy or quota exceeded. Try again later."


# Test prompt
prompt = "Explain binary search in simple terms"

result = call_gemini(prompt)

print("\n===== GEMINI RESPONSE =====\n")
print(result)

