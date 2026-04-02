import fitz  # PyMuPDF
from pdf2image import convert_from_path
import pytesseract

# ✅ Tesseract path
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

# ✅ Poppler path
POPPLER_PATH = r"C:\Users\KIIT0001\Downloads\Release-25.12.0-0 (1)\poppler-25.12.0\Library\bin"


def extract_text(pdf_path: str):
    print("📄 Trying normal text extraction...")

    # ========= NORMAL EXTRACTION =========
    doc = fitz.open(pdf_path)
    text = ""

    for page in doc:
        text += page.get_text()

    doc.close()

    # ========= IF TEXT FOUND =========
    if len(text.strip()) > 100:
        print("✅ Normal text extraction SUCCESS")
        return text

    # ========= OCR FALLBACK =========
    print("⚠️ No text found → switching to OCR...")

    pages = convert_from_path(pdf_path, poppler_path=POPPLER_PATH)

    ocr_text = ""

    for i, page in enumerate(pages):
        page_text = pytesseract.image_to_string(page)
        ocr_text += page_text + "\n"

    print("✅ OCR extraction SUCCESS")

    return ocr_text