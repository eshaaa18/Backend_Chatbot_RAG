from fastapi import APIRouter, UploadFile, File, HTTPException

router = APIRouter(prefix="/pyqs", tags=["PYQs"])

pyqs_db = []


# ✅ GET ALL PYQS
@router.get("/", summary="Get all PYQs")
def get_pyqs():
    return pyqs_db


# ✅ FILTER PYQS
@router.get("/filter", summary="Filter PYQs")
def filter_pyqs(subject: str = None, year: int = None):
    result = pyqs_db

    if subject:
        result = [p for p in result if p["subject"] == subject]

    if year:
        result = [p for p in result if p["year"] == year]

    return result


# ✅ UPLOAD PYQ
@router.post("/upload", summary="Upload PYQ")
def upload_pyq(
    title: str,
    subject: str,
    year: int,
    semester: int,
    exam_type: str,
    pages: int,
    file: UploadFile = File(...)
):
    pyq = {
        "id": len(pyqs_db) + 1,
        "title": title,
        "subject": subject,
        "year": year,
        "semester": semester,
        "exam_type": exam_type,
        "pages": pages,
        "filename": file.filename
    }

    pyqs_db.append(pyq)
    return {"message": "PYQ uploaded", "data": pyq}


# ✅ DELETE PYQ
@router.delete("/{pyq_id}", summary="Delete PYQ")
def delete_pyq(pyq_id: int):
    for pyq in pyqs_db:
        if pyq["id"] == pyq_id:
            pyqs_db.remove(pyq)
            return {"message": "PYQ deleted"}
    raise HTTPException(status_code=404, detail="PYQ not found")