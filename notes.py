from fastapi import APIRouter, UploadFile, File, HTTPException

router = APIRouter(prefix="/notes", tags=["Notes"])

notes_db = []


# ✅ GET ALL NOTES
@router.get("/", summary="Get all notes")
def get_notes():
    return notes_db


# ✅ GET NOTE BY ID
@router.get("/{note_id}", summary="Get note by ID")
def get_note(note_id: int):
    for note in notes_db:
        if note["id"] == note_id:
            return note
    raise HTTPException(status_code=404, detail="Note not found")


# ✅ UPLOAD NOTE
@router.post("/upload", summary="Upload a note")
def upload_note(
    title: str,
    subject: str,
    semester: int,
    pages: int,
    file: UploadFile = File(...)
):
    note = {
        "id": len(notes_db) + 1,
        "title": title,
        "subject": subject,
        "semester": semester,
        "pages": pages,
        "filename": file.filename
    }
    notes_db.append(note)
    return {"message": "Note uploaded", "data": note}


# ✅ DELETE NOTE
@router.delete("/{note_id}", summary="Delete note")
def delete_note(note_id: int):
    for note in notes_db:
        if note["id"] == note_id:
            notes_db.remove(note)
            return {"message": "Note deleted"}
    raise HTTPException(status_code=404, detail="Note not found")