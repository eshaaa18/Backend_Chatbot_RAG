
from fastapi import APIRouter, UploadFile, File, HTTPException, Form
import os
import uuid
import re
import random
from chunking import process_pdf
from embedding import generate_embeddings
from test_extract import extract_text
from question_extractor import extract_exam_questions
from ai_question_extractor import extract_questions_ai

router = APIRouter(prefix="/documents", tags=["Documents"])

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

documents_db = []


def clean_text(text):
    text = text.replace("\n", " ").replace("\t", " ")
    text = re.sub(r"\s+", " ", text)
    text = re.sub(r"[^a-zA-Z0-9.,() ]", "", text)
    return text.strip()


def generate_questions(text, mode="text"):
    text = clean_text(text)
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

        if mode == "ocr":
            if (
                len(s) < 30 or
                len(s) > 120 or
                "SECTION" in s or
                "Time" in s or
                "Marks" in s or
                "Answer" in s
            ):
                continue

            topic = s[:60]
            q = random.choice(patterns).format(topic)

            questions.append({"question": q})

        else:
            if (
                len(s) < 40 or
                len(s) > 200 or
                "figure" in s.lower() or
                "table" in s.lower() or
                "chapter" in s.lower() or
                "page" in s.lower()
            ):
                continue

            topic = s[:80]
            q = random.choice(patterns).format(topic)

            questions.append({"question": q})

        if len(questions) == 5:
            break

    return questions


@router.get("/", summary="Get all documents")
def get_documents():
    return [
        {
            "id": doc["id"],
            "filename": doc["filename"],
            "questions": doc["questions"]
        }
        for doc in documents_db
    ]


@router.get("/{doc_id}", summary="Get document by ID")
def get_document(doc_id: int):
    for doc in documents_db:
        if doc["id"] == doc_id:
            return {
                "id": doc["id"],
                "filename": doc["filename"],
                "questions": doc["questions"]
            }
    raise HTTPException(status_code=404, detail="Document not found")


@router.post("/upload", summary="Upload → Extract → Questions")
async def upload_document(file: UploadFile = File(...)):

    file_id = str(uuid.uuid4())
    file_path = f"{UPLOAD_DIR}/{file_id}.pdf"

    with open(file_path, "wb") as f:
        f.write(await file.read())

    text = extract_text(file_path)

    mode = "text"

    if len(text.strip()) < 100:
        text = process_pdf(file_path, file_id)
        mode = "ocr"

    if len(text.strip()) == 0:
        raise HTTPException(status_code=400, detail="No text extracted")

    try:
        generate_embeddings(file_id)
    except:
        pass

    # 🔥 STEP 1: Try AI extraction
    try:
        questions = await extract_questions_ai(text)
    except:
        questions = []

    # 🔥 STEP 2: Fallback to regex
    if not questions or len(questions) == 0:
        questions = extract_exam_questions(text)

    # 🔥 STEP 3: Final fallback (generated)
    if not questions or len(questions) == 0:
        questions = generate_questions(text, mode=mode)

    doc = {
        "id": len(documents_db) + 1,
        "filename": file.filename,
        "document_id": file_id,
        "text": text,
        "questions": questions
    }

    documents_db.append(doc)

    return {
        "message": "Document processed successfully",
        "data": {
            "id": doc["id"],
            "filename": doc["filename"],
            "questions": doc["questions"]
        }
    }


@router.delete("/{doc_id}", summary="Delete document")
def delete_document(doc_id: int):
    for doc in documents_db:
        if doc["id"] == doc_id:
            documents_db.remove(doc)
            return {"message": "Document deleted"}

    raise HTTPException(status_code=404, detail="Document not found")


@router.post("/upload-file", summary=" Simple Upload UI")
async def upload_file_ui(file: UploadFile = File(...), title: str = Form(...)):
    file_path = f"{UPLOAD_DIR}/{file.filename}"

    with open(file_path, "wb") as f:
        f.write(await file.read())

    return {
        "message": "File uploaded successfully",
        "filename": file.filename,
        "title": title
    }
