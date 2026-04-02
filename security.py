from fastapi import Header, HTTPException, Depends
from supabase import create_client
from dotenv import load_dotenv
import os

load_dotenv()

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")

supabase = create_client(SUPABASE_URL, SUPABASE_KEY)


def verify_user(authorization: str = Header(...)):

    if not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Invalid token")

    token = authorization.split(" ")[1]

    user = supabase.auth.get_user(token)

    if not user:
        raise HTTPException(status_code=401, detail="Unauthorized")

    return user


def verify_admin(user=Depends(verify_user)):

    email = user.user.email

    response = supabase.table("users") \
        .select("role") \
        .eq("email", email) \
        .single() \
        .execute()

    if response.data["role"] != "admin":
        raise HTTPException(status_code=403, detail="Admin access required")

    return user