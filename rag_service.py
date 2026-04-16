
from __future__ import annotations
import json
import logging
import os
import asyncio
from typing import AsyncGenerator, Optional

from dotenv import load_dotenv
import google.generativeai as genai
from sentence_transformers import SentenceTransformer, CrossEncoder
from supabase import create_client

load_dotenv()
log = logging.getLogger(__name__)

supabase = create_client(os.getenv("SUPABASE_URL"), os.getenv("SUPABASE_KEY"))

genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
model = genai.GenerativeModel("gemini-1.5-flash")

_bi_encoder: Optional[SentenceTransformer] = None
_cross_encoder: Optional[CrossEncoder] = None

EMBED_MODEL = os.getenv("EMBEDDING_MODEL", "all-mpnet-base-v2")
RERANK_MODEL = "cross-encoder/ms-marco-MiniLM-L-6-v2"


def _bi() -> SentenceTransformer:
    global _bi_encoder
    if _bi_encoder is None:
        _bi_encoder = SentenceTransformer(EMBED_MODEL)
    return _bi_encoder


def _cross() -> CrossEncoder:
    global _cross_encoder
    if _cross_encoder is None:
        _cross_encoder = CrossEncoder(RERANK_MODEL)
    return _cross_encoder


def _embed(text: str) -> list[float]:
    return _bi().encode(text, normalize_embeddings=True).tolist()


def _retrieve(question: str, document_id: str, top_k: int = 8) -> list[dict]:
    qe = _embed(question)
    resp = supabase.rpc(
        "match_chunks",
        {
            "query_embedding": qe,
            "match_threshold": 0.45,
            "match_count": top_k,
            "doc_id": document_id,
        },
    ).execute()
    return resp.data or []


def _rerank(question: str, chunks: list[dict], top_n: int = 5) -> list[dict]:
    if not chunks:
        return []
    pairs = [(question, c["chunk_text"]) for c in chunks]
    scores = _cross().predict(pairs)
    ranked = sorted(zip(scores, chunks), key=lambda x: x[0], reverse=True)
    return [c for _, c in ranked[:top_n]]


def _build_context(chunks: list[dict]) -> str:
    return "\n\n".join(
        [f"[Chunk {i+1}] {c['chunk_text']}" for i, c in enumerate(chunks)]
    )


async def _call_gemini(prompt: str):
    return await asyncio.to_thread(model.generate_content, prompt)


async def stream_answer(
    question: str,
    document_id: str,
    history: list[dict] | None = None,
) -> AsyncGenerator[str, None]:

    chunks = _retrieve(question, document_id)
    top = _rerank(question, chunks)
    context = _build_context(top)

    recent_history = history[-4:] if history else []

    prompt = f"""
You are an expert tutor helping a student.

Step 1: Identify question type (definition/concept/theory/numerical/comparison)

Step 2: Answer in this format:

Type: <type>

Explanation:
<simple explanation>

Key Points:
- point 1
- point 2

Example:
<if applicable>

Summary:
<1-2 line summary>

Rules:
- Use ONLY provided context
- If missing info → say "Not enough information in context"
- Keep answer under 200 words
- Be clear and student-friendly

CONTEXT:
{context}

CHAT HISTORY:
{recent_history}

QUESTION:
{question}
"""

    response = model.generate_content(prompt, stream=True)

    for chunk in response:
        if chunk.text:
            yield chunk.text


async def get_answer(
    question: str,
    document_id: str,
    history: list[dict] | None = None,
) -> str:
    parts = []
    async for tok in stream_answer(question, document_id, history):
        parts.append(tok)
    return "".join(parts)


async def generate_report(text: str) -> str:
    response = await _call_gemini(f"""
You are an expert academic analyst.

Return ONLY well-structured Markdown.

Analyze this exam paper and produce:

## 1. Key Topics
## 2. Frequently Repeated Questions
## 3. Core Concepts to Master
## 4. Predicted Exam Questions

PAPER:
{text[:10000]}
""")

    return response.text


async def generate_quiz(text: str, num_questions: int = 5) -> list[dict]:
    response = await _call_gemini(f"""
Generate {num_questions} multiple-choice questions.

Return ONLY JSON:
{{
"questions":[
{{"question":"...","options":{{"A":"...","B":"...","C":"...","D":"..."}},
"answer":"A","explanation":"..."}}
]
}}

CONTENT:
{text[:10000]}
""")

    return json.loads(response.text)["questions"]


async def generate_study_plan(
    report: str,
    days_available: int = 7,
    hours_per_day: int = 4,
) -> dict:
    response = await _call_gemini(f"""
Create a {days_available}-day study plan ({hours_per_day}h/day).

Return ONLY JSON:
{{
"overview":"...",
"days":[
{{"day":1,"focus":"...","tasks":["..."],"hours":{hours_per_day},"priority":"high"}}
],
"tips":["..."]
}}

REPORT:
{report[:10000]}
""")

    return json.loads(response.text)

