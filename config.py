# config.py
from pathlib import Path
from dotenv import load_dotenv
import os

load_dotenv()

BASE_DIR = Path(__file__).parent

MODEL_BACKEND: str = os.getenv("MODEL_BACKEND", "groq").lower()

GROQ_API_KEY: str   = os.getenv("GROQ_API_KEY", "")
GROQ_MODEL: str     = "llama-3.3-70b-versatile"

SECRET_KEY: str             = os.getenv("SECRET_KEY", "dev-secret-change-me")
ALGORITHM: str              = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "60"))

UPLOAD_DIR = Path(os.getenv("UPLOAD_DIR", BASE_DIR / "uploads"))
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

LOCAL_MODEL_NAME: str = os.getenv("LOCAL_MODEL_NAME", "Qwen/Qwen2-VL-7B-Instruct")
LOCAL_USE_4BIT: bool  = os.getenv("LOCAL_USE_4BIT", "true").lower() == "true"
LOCAL_USE_CPU: bool   = os.getenv("LOCAL_USE_CPU", "false").lower() == "true"