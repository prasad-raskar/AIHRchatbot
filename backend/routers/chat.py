from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
import database
import auth as auth_utils

from models.user import User as UserModel
from schemas.chat import ChatRequest, ChatResponse
from services.chatbot import get_hr_chatbot

router = APIRouter(
    prefix="/chat",
    tags=["Chatbot"]
)

@router.post("/", response_model=ChatResponse)
async def chat_with_hr_bot(
    request: ChatRequest, 
    current_user: UserModel = Depends(auth_utils.get_current_user),
    db: Session = Depends(database.get_db)
):
    # Retrieve the appropriate chatbot (AI or Rule-based)
    bot = get_hr_chatbot(db=db, current_user=current_user, use_ai=True)
    reply = bot.process_message(request.message)
    return {"reply": reply}
