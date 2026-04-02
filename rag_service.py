from supabase import create_client
from dotenv import load_dotenv
from sentence_transformers import SentenceTransformer
from groq import Groq
import os

load_dotenv()

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

supabase = create_client(SUPABASE_URL, SUPABASE_KEY)
embedding_model = SentenceTransformer("all-MiniLM-L6-v2")
client = Groq(api_key=GROQ_API_KEY)


def get_answer(question: str, document_id: str):
    # 1. Create embedding
    query_embedding = embedding_model.encode(question).tolist()

    # 2. Fetch relevant chunks
    response = supabase.rpc(
        "match_chunks",
        {
            "query_embedding": query_embedding,
            "match_threshold": 0.7,
            "match_count": 3,
            "doc_id": document_id
        }
    ).execute()

    matched_chunks = response.data or []

    if not matched_chunks:
        return "No relevant information found."

    # 3. Build context
    context_text = ""
    for chunk in matched_chunks:
        context_text += chunk["chunk_text"] + "\n"

    # 4. Groq LLM
    completion = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {"role": "system", "content": "Answer ONLY from the provided context."},
            {"role": "user", "content": f"Context:\n{context_text}\n\nQuestion:\n{question}"}
        ]
    )

    return completion.choices[0].message.content


def generate_report(text: str):
    completion = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {
                "role": "user",
                "content": f"""
Analyze this exam paper and generate:

1. Important topics
2. Repeated questions
3. Key concepts
4. Likely exam questions

Text:
{text[:8000]}
"""
            }
        ]
    )

    return completion.choices[0].message.content

# ───────────────── QUIZ ─────────────────

def generate_quiz(text: str, num_questions: int = 5):

    completion = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {
                "role": "user",
                "content": f"""
Generate {num_questions} MCQ questions from this content.

Return ONLY JSON:
{{
  "questions": [
    {{
      "question": "...",
      "options": {{"A": "...", "B": "...", "C": "...", "D": "..."}},
      "answer": "A",
      "explanation": "..."
    }}
  ]
}}

Content:
{text[:8000]}
"""
            }
        ]
    )

    import json
    return json.loads(completion.choices[0].message.content)["questions"]


# ───────────────── STUDY PLAN ─────────────────

def generate_study_plan(report: str, days: int = 7, hours: int = 4):

    completion = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {
                "role": "user",
                "content": f"""
Create a {days}-day study plan ({hours}h/day).

Return ONLY JSON:
{{
  "overview": "...",
  "days": [
    {{
      "day": 1,
      "focus": "...",
      "tasks": ["..."],
      "hours": {hours},
      "priority": "high"
    }}
  ],
  "tips": ["..."]
}}

Report:
{report[:8000]}
"""
            }
        ]
    )

    import json
    return json.loads(completion.choices[0].message.content)


# ───────────────── STREAM CHAT ─────────────────

def stream_answer(question: str, document_id: str):
    query_embedding = embedding_model.encode(question).tolist()

    response = supabase.rpc(
        "match_chunks",
        {
            "query_embedding": query_embedding,
            "match_threshold": 0.7,
            "match_count": 3,
            "doc_id": document_id
        }
    ).execute()

    matched_chunks = response.data or []

    context_text = ""
    for chunk in matched_chunks:
        context_text += chunk["chunk_text"] + "\n"

    stream = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {"role": "system", "content": "Answer ONLY from context."},
            {"role": "user", "content": f"Context:\n{context_text}\n\nQuestion:\n{question}"}
        ],
        stream=True
    )

    for chunk in stream:
        delta = chunk.choices[0].delta.content
        if delta:
            yield delta