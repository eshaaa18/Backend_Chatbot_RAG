"""
embedding.py  –  Batch embedding generation with progress logging
"""

from __future__ import annotations
import os
import logging
from typing import Optional

from sentence_transformers import SentenceTransformer
from supabase import create_client
from dotenv import load_dotenv

load_dotenv()
log = logging.getLogger(__name__)

supabase = create_client(
    os.getenv("SUPABASE_URL"),
    os.getenv("SUPABASE_KEY"),
)

# Upgrade: larger model → better semantic quality (still free/local)
MODEL_NAME = os.getenv("EMBEDDING_MODEL", "all-mpnet-base-v2")
_model: Optional[SentenceTransformer] = None


def _get_model() -> SentenceTransformer:
    global _model
    if _model is None:
        log.info("Loading embedding model: %s", MODEL_NAME)
        _model = SentenceTransformer(MODEL_NAME)
    return _model


BATCH_SIZE = 64   # encode this many chunks at once (GPU-friendly)


def generate_embeddings(document_id: str) -> int:
    """
    Fetch all un-embedded chunks for *document_id*, encode in batches,
    and write back.  Returns the number of chunks processed.
    """
    response = (
        supabase.table("chunks")
        .select("id, chunk_text")
        .eq("document_id", document_id)
        .is_("embedding", None)
        .execute()
    )
    chunks = response.data
    if not chunks:
        log.info("No un-embedded chunks for document %s", document_id)
        return 0

    model = _get_model()
    texts = [c["chunk_text"] for c in chunks]

    all_embeddings = model.encode(
        texts,
        batch_size=BATCH_SIZE,
        show_progress_bar=True,
        normalize_embeddings=True,   # cosine ≡ dot-product after normalisation
    )

    updated = 0
    for chunk, emb in zip(chunks, all_embeddings):
        supabase.table("chunks").update(
            {"embedding": emb.tolist()}
        ).eq("id", chunk["id"]).execute()
        updated += 1

    log.info("Embedded %d chunks for document %s", updated, document_id)
    return updated