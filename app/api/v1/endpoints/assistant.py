from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from app.agents.main_agent import main_agent
from app.agents.rag_agent import add_document
from app.agents.resume_agent import resume_agent
from app.core.dependencies import get_current_user_id
from app.api.v1.endpoints.resume import UPLOAD_DIR

router = APIRouter(prefix="/assistant", tags=["AI Assistant"])


class ChatRequest(BaseModel):
    message: str


# Uploaded resume ko vector DB mein daalo
@router.post("/knowledge/{filename}")
def add_knowledge(filename: str, user_id: int = Depends(get_current_user_id)):
    try:
        text = resume_agent.extract_text(str(UPLOAD_DIR / Path(filename).name))
    except (FileNotFoundError, ValueError) as e:
        raise HTTPException(status_code=400, detail=str(e))

    return {"success": True, "chunks": add_document(text, user_id)}


# Main agent se baat karo
@router.post("/chat")
def chat(request: ChatRequest, user_id: int = Depends(get_current_user_id)):
    result = main_agent.invoke({"message": request.message, "user_id": user_id})
    return {"agent_used": result.get("route"), "answer": result.get("answer")}