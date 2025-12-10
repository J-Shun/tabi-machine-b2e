from fastapi import APIRouter
from app.models.tabi_modal import TabiRequest, TabiResponse

router = APIRouter()

@router.post("/tabi", response_model=TabiResponse)
def handle_tabi(request: TabiRequest):
    """
    This endpoint is designed for Tabi Machine.
    Send JSON with {"text": "..."} and get a processed result.
    """
    reply_text=f"Tabi sent: {request.text}"
    
    return TabiResponse(reply=reply_text)