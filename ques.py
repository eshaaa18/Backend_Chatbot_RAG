from supabase import create_client
from dotenv import load_dotenv
from openai import OpenAI
import os

load_dotenv()

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

supabase = create_client(SUPABASE_URL, SUPABASE_KEY)
client = OpenAI(api_key=OPENAI_API_KEY)

question = input("Ask your question: ")

query_embedding = client.embeddings.create(
    model="text-embedding-3-small",
    input=question
).data[0].embedding

response = supabase.rpc(
    "match_chunks",
    {
        "query_embedding": query_embedding,
        "match_threshold": 0.7,
        "match_count": 3
    }
).execute()

matched_chunks = response.data

print("\nTop matched chunks:\n")

context_text = ""

for chunk in matched_chunks:
    print("Similarity:", chunk["similarity"])
    print(chunk["chunk_text"][:200], "\n")
    context_text += chunk["chunk_text"] + "\n"

completion = client.chat.completions.create(
    model="gpt-4o-mini",
    messages=[
        {"role": "system", "content": "Answer only from the provided context."},
        {"role": "user", "content": f"Context:\n{context_text}\n\nQuestion:\n{question}"}
    ]
)

print("\nFinal Answer:\n")
print(completion.choices[0].message.content)