from sentence_transformers import SentenceTransformer
from supabase import create_client
import os
from dotenv import load_dotenv

load_dotenv()

model = SentenceTransformer("all-MiniLM-L6-v2")

supabase = create_client(
    os.getenv("SUPABASE_URL"),
    os.getenv("SUPABASE_KEY")
)


def generate_embeddings(document_id):
    response = supabase.table("chunks") \
        .select("*") \
        .eq("document_id", document_id) \
        .is_("embedding", None) \
        .execute()

    chunks = response.data

    for chunk in chunks:
        embedding = model.encode(chunk["chunk_text"]).tolist()

        supabase.table("chunks") \
            .update({"embedding": embedding}) \
            .eq("id", chunk["id"]) \
            .execute()