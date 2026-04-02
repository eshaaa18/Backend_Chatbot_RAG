from supabase import create_client
import os
from dotenv import load_dotenv
import pytesseract
from pdf2image import convert_from_path

load_dotenv()

supabase = create_client(
    os.getenv("SUPABASE_URL"),
    os.getenv("SUPABASE_KEY")
)

pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
poppler_path = r"C:\Users\KIIT0001\Downloads\Release-25.12.0-0\poppler-25.12.0\Library\bin"


def process_pdf(pdf_path, document_id):
    pages = convert_from_path(pdf_path, dpi=300, poppler_path=poppler_path)

    full_text = ""

    for page in pages:
        text = pytesseract.image_to_string(page, lang="eng")
        full_text += text + "\n"

    clean_text = " ".join(full_text.split())

    words = clean_text.split()
    chunks = []

    CHUNK_SIZE = 500

    for i in range(0, len(words), CHUNK_SIZE):
        chunk = " ".join(words[i:i + CHUNK_SIZE])
        chunks.append(chunk)

    for chunk in chunks:
        supabase.table("chunks").insert({
            "document_id": document_id,
            "chunk_text": chunk
        }).execute()

    return clean_text