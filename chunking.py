"""
chunking.py  –  Smart PDF chunking with overlap and sentence awareness
"""

from __future__ import annotations
import os
import re
from pathlib import Path
from typing import Generator

import pytesseract
from pdf2image import convert_from_path
from supabase import create_client
from dotenv import load_dotenv

load_dotenv()

supabase = create_client(
    os.getenv("SUPABASE_URL"),
    os.getenv("SUPABASE_KEY"),
)

pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
POPPLER_PATH = r"C:\Users\KIIT0001\Downloads\Release-25.12.0-0\poppler-25.12.0\Library\bin"

# ── Chunking knobs ──────────────────────────────────────────────────────────
CHUNK_SIZE    = 400   # target words per chunk
CHUNK_OVERLAP = 80    # words shared between consecutive chunks
MIN_CHUNK     = 50    # discard chunks shorter than this


def _ocr_pdf(pdf_path: str) -> list[str]:
    """Return per-page OCR text."""
    pages = convert_from_path(pdf_path, dpi=300, poppler_path=POPPLER_PATH)
    return [pytesseract.image_to_string(p, lang="eng") for p in pages]


def _split_sentences(text: str) -> list[str]:
    """Very lightweight sentence splitter (no NLTK dependency)."""
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+", text) if s.strip()]


def _sliding_window_chunks(
    sentences: list[str],
    chunk_size: int = CHUNK_SIZE,
    overlap: int = CHUNK_OVERLAP,
) -> Generator[str, None, None]:
    """
    Accumulate sentences into word-budget windows with overlap.
    Overlap is implemented by re-feeding the tail sentences of the
    previous chunk into the next one.
    """
    current: list[str] = []
    current_words = 0
    overlap_sentences: list[str] = []

    for sent in sentences:
        words_in_sent = len(sent.split())
        if current_words + words_in_sent > chunk_size and current:
            chunk_text = " ".join(current)
            if len(chunk_text.split()) >= MIN_CHUNK:
                yield chunk_text
            # build overlap tail
            tail: list[str] = []
            tail_words = 0
            for s in reversed(current):
                w = len(s.split())
                if tail_words + w > overlap:
                    break
                tail.insert(0, s)
                tail_words += w
            current = tail[:]
            current_words = tail_words

        current.append(sent)
        current_words += words_in_sent

    if current:
        chunk_text = " ".join(current)
        if len(chunk_text.split()) >= MIN_CHUNK:
            yield chunk_text


def process_pdf(pdf_path: str, document_id: str) -> str:
    """
    OCR → clean → chunk with overlap → upsert to Supabase.
    Returns full clean text.
    """
    raw_pages  = _ocr_pdf(pdf_path)
    full_text  = "\n".join(raw_pages)
    clean_text = " ".join(full_text.split())          # collapse whitespace
    sentences  = _split_sentences(clean_text)

    rows = [
        {
            "document_id": document_id,
            "chunk_text":  chunk,
            "chunk_index": idx,
        }
        for idx, chunk in enumerate(_sliding_window_chunks(sentences))
    ]

    if rows:
        # Batch insert (Supabase accepts lists)
        supabase.table("chunks").insert(rows).execute()

    return clean_text