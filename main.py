from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# ================= IMPORT ROUTERS =================
from auth import router as auth_router
from documents import router as documents_router
from chat import chat_router, quiz_router, study_router
from notes import router as notes_router
from pyqs import router as pyqs_router
from health import router as health_router


# ================= CREATE APP =================
app = FastAPI(
    title="KompassAI ",
    description="""
AI-powered student assistant

Features:
- Documents (OCR + Questions)
-  Notes
-  PYQs
-  Chat
-  Quiz Generator
-  Study Plan
""",
    version="1.0.0"
)


# ================= CORS =================
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ================= INCLUDE ROUTERS =================
app.include_router(auth_router)
app.include_router(documents_router)
app.include_router(chat_router)
app.include_router(quiz_router)
app.include_router(study_router)
app.include_router(notes_router)
app.include_router(pyqs_router)
app.include_router(health_router)


# ================= ROOT =================
@app.get("/", tags=["Health"], summary="Check API status")
def home():
    return {"message": "Backend running 🚀"}


# ================= DEBUG (OPTIONAL) =================
print("🔥 MAIN.PY IS RUNNING")