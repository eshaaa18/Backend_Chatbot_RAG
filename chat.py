
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field
import re

import rag_service
from session_store import store
from security import verify_user

router = APIRouter(tags=["Chat"])


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=2000)


def _require_report(session):
    if not session.analysis_report:
        raise HTTPException(status_code=400, detail="Upload and analyse a PDF first.")


def _require_text(session):
    if not session.pdf_text:
        raise HTTPException(status_code=400, detail="Upload a PDF first.")


def _sse(data: str) -> str:
    return f"data: {data}\n\n"


def _require_session(session):
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")


# 🔥 NEW: extract question id like Q1(a)
def extract_qid(message: str):
    match = re.search(r"q?\d+\(?[a-z]?\)?", message.lower())
    return match.group() if match else None


# 🔥 NEW: fetch actual question
def get_question(session, qid: str):
    if not hasattr(session, "questions"):
        return None

    for q in session.questions:
        if q.get("id", "").lower() == qid.lower():
            return q.get("question")
    return None


@router.post("/chat")
async def chat(req: ChatRequest, user=Depends(verify_user)):
    session = store.get(user.user.id)
    _require_session(session)
    _require_report(session)

    user_message = req.message

    # 🔥 detect Q1(a) style queries
    qid = extract_qid(user_message)

    if qid:
        actual_q = get_question(session, qid)
        if actual_q:
            user_message = actual_q

    answer = await rag_service.get_answer(
        user_message,
        session.analysis_report,
        list(session.chat_history),
    )

    session.chat_history.append({"role": "user", "content": req.message})
    session.chat_history.append({"role": "assistant", "content": answer})

    return {"question": req.message, "answer": answer}


@router.post("/chat/stream")
async def chat_stream(req: ChatRequest, user=Depends(verify_user)):
    session = store.get(user.user.id)
    _require_session(session)
    _require_report(session)

    user_message = req.message

    # 🔥 detect Q1(a)
    qid = extract_qid(user_message)

    if qid:
        actual_q = get_question(session, qid)
        if actual_q:
            user_message = actual_q

    async def generate():
        full = []
        try:
            async for tok in rag_service.stream_answer(
                user_message,
                session.analysis_report,
                list(session.chat_history),
            ):
                full.append(tok)
                yield _sse(tok)

            answer = "".join(full)

            session.chat_history.append({"role": "user", "content": req.message})
            session.chat_history.append({"role": "assistant", "content": answer})

            yield _sse("[DONE]")

        except Exception as e:
            yield _sse(f"[ERROR] {str(e)}")

    return StreamingResponse(generate(), media_type="text/event-stream")


@router.post("/quiz")
async def quiz(user=Depends(verify_user)):
    session = store.get(user.user.id)
    _require_session(session)
    _require_text(session)

    questions = await rag_service.generate_quiz(session.pdf_text, 5)
    return {"questions": questions}


@router.post("/study-plan")
async def study_plan(user=Depends(verify_user)):
    session = store.get(user.user.id)
    _require_session(session)
    _require_report(session)

    plan = await rag_service.generate_study_plan(
        session.analysis_report,
        days_available=7,
        hours_per_day=4,
    )
    return plan


@router.post("/chat/clear")
def clear_chat(user=Depends(verify_user)):
    store.clear_chat(user.user.id)
    return {"message": "Chat history cleared."}
