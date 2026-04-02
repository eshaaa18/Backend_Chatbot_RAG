from fastapi import APIRouter

router = APIRouter(tags=["Health"])


@router.get("/health", summary="Check API health")
def health_check():
    return {
        "status": "OK",
        "message": "Backend is running "
    }