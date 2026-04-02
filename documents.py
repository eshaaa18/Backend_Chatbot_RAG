from fastapi import APIRouter, UploadFile, File, HTTPException, Form
import os
import uuid
import re
import random
from chunking import process_pdf
from embedding import generate_embeddings
from test_extract import extract_text

router = APIRouter(prefix="/documents", tags=["Documents"])

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

documents_db = []


# ================= CLEAN TEXT =================
def clean_text(text):
    text = text.replace("\n", " ").replace("\t", " ")
    text = re.sub(r"\s+", " ", text)
    text = re.sub(r"[^a-zA-Z0-9., ]", "", text)
    return text.strip()


# ================= QUESTION GENERATOR =================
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

        # 🔥 OCR MODE (UNCHANGED)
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

            questions.append({
                "question": q
            })

        # ✅ TEXT PDF MODE (IMPROVED)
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

            questions.append({
                "question": q
            })

        if len(questions) == 5:
            break

    return questions


# ================= GET ALL =================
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


# ================= GET ONE =================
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


# ================= UPLOAD =================
@router.post("/upload", summary="Upload → Extract → Questions")
async def upload_document(file: UploadFile = File(...)):

    file_id = str(uuid.uuid4())
    file_path = f"{UPLOAD_DIR}/{file_id}.pdf"

    with open(file_path, "wb") as f:
        f.write(await file.read())

    print("📂 File saved:", file_path)

    text = extract_text(file_path)

    # 🔥 Detect OCR vs TEXT automatically
    mode = "text"

    if len(text.strip()) < 100:
        print("⚠️ Using OCR fallback...")
        text = process_pdf(file_path, file_id)
        mode = "ocr"

    if len(text.strip()) == 0:
        raise HTTPException(status_code=400, detail="No text extracted")

    print("✅ Text length:", len(text))

    try:
        generate_embeddings(file_id)
    except:
        print("⚠️ embeddings skipped")

    # 🔥 Pass mode here
    questions = generate_questions(text, mode=mode)

    doc = {
        "id": len(documents_db) + 1,
        "filename": file.filename,
        "document_id": file_id,
        "text": text,   # ⚠️ IMPORTANT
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


# ================= DELETE =================
@router.delete("/{doc_id}", summary="Delete document")
def delete_document(doc_id: int):
    for doc in documents_db:
        if doc["id"] == doc_id:
            documents_db.remove(doc)
            return {"message": "Document deleted"}

    raise HTTPException(status_code=404, detail="Document not found")


# ================= SIMPLE UPLOAD =================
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