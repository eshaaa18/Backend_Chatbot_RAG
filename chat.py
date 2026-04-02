from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
import random
import re

from documents import documents_db


# ================== REQUEST MODEL ==================
class ChatRequest(BaseModel):
    message: str


# ================= CLEAN TEXT ==================
def clean_text(text):
    text = text.replace("\n", " ").replace("\t", " ")
    text = re.sub(r"\s+", " ", text)
    text = re.sub(r"[^a-zA-Z0-9., ]", "", text)
    return text.strip()


# ================== CHAT ==================
chat_router = APIRouter(prefix="/chat", tags=["Chat"])


@chat_router.post("/", summary="Ask question to AI")
def chat(req: ChatRequest):

    if len(documents_db) == 0:
        return {
            "question": req.message,
            "answer": "SORRY. NOT THAT INTELLIGENT ENOUGH RIGHT NOW."
        }

    text = clean_text(documents_db[-1]["text"])

    return {
        "question": req.message,
        # ✅ ONLY THIS LINE CHANGED
        "answer": "I'm not connected to an AI model yet. This feature will be available soon."
    }


@chat_router.post("/stream", summary="Stream AI response")
def chat_stream(req: ChatRequest):
    return {"message": "Streaming response..."}


# ================== QUIZ ==================
quiz_router = APIRouter(prefix="/quiz", tags=["Quiz & Study Plan"])


def generate_questions(text):
    text = clean_text(text)

    # 🔥 Better sentence splitting
    sentences = re.split(r'[.!?]', text)

    questions = []

    patterns = [
        "Explain {}",
        "Discuss {}",
        "Compare {}",
        "Analyze {}",
        "Describe {}"
    ]

    for s in sentences:
        s = s.strip()

        # 🔥 Strong filtering (works for both OCR + text PDFs)
        if (
            len(s) < 40 or
            len(s) > 200 or
            any(x in s.lower() for x in [
                "section", "time", "marks",
                "answer", "question paper",
                "figure", "table", "page"
            ])
        ):
            continue

        topic = s[:80]

        q = random.choice(patterns).format(topic)

        questions.append({
            "question": q
        })

        if len(questions) == 5:
            break

    return questions


@quiz_router.post("/", summary="Generate quiz from uploaded document")
def quiz():

    if len(documents_db) == 0:
        raise HTTPException(status_code=400, detail="No document uploaded")

    text = documents_db[-1]["text"]

    questions = generate_questions(text)

    return {"questions": questions}


# ================== STUDY PLAN ==================
study_router = APIRouter(prefix="/study-plan", tags=["Quiz & Study Plan"])


@study_router.post("/", summary="Generate study plan")
def study_plan():
    return {
        "overview": "7-day plan",
        "days": [
            {"day": 1, "task": "Study basics"}
        ]
    }