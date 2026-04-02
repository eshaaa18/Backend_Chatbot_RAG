from supabase import create_client
from dotenv import load_dotenv
import os

load_dotenv()

url = os.getenv("SUPABASE_URL")
key = os.getenv("SUPABASE_KEY")

supabase = create_client(url, key)

data = {
    "title": "AI PYQ 2025",
    "subject": "AI",
    "type": "PYQ",
    "file_url": "https://tktcxpxcynuzqilhrqtm.supabase.co/storage/v1/object/public/6thsem-pyq/AI-2025.pdf"
}

res = supabase.table("documents").insert(data).execute()

print(res)