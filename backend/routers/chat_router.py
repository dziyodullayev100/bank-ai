from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
import httpx, os

from database import get_db
from models import User, ChatSession, ChatMessage
from auth import oauth2_scheme, get_current_user
from schemas import ChatRequest, ChatResponse

router = APIRouter(prefix="/chat", tags=["AI Chat"])
AI_SERVICE_URL = os.getenv("AI_SERVICE_URL", "http://localhost:8001")


@router.post("/message", response_model=ChatResponse)
async def send_message(payload: ChatRequest, token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    employee_id = get_current_user(token)
    user = db.query(User).filter(User.employee_id == employee_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="Foydalanuvchi topilmadi")

    # Session yaratish yoki topish
    session_id = payload.session_id
    if not session_id:
        session = ChatSession(user_id=user.id)
        db.add(session)
        db.commit()
        db.refresh(session)
        session_id = session.id
    else:
        session = db.query(ChatSession).filter(ChatSession.id == session_id, ChatSession.user_id == user.id).first()
        if not session:
            raise HTTPException(status_code=404, detail="Chat session topilmadi")

    # Foydalanuvchi xabarini saqlash
    user_msg = ChatMessage(session_id=session_id, role="user", content=payload.message)
    db.add(user_msg)
    db.commit()

    # AI servisga so'rov
    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            r = await client.post(f"{AI_SERVICE_URL}/rag/query", json={"question": payload.message, "user_id": user.id})
            r.raise_for_status()
            data = r.json()
            ai_response = data.get("answer", "Kechirasiz, javob topilmadi.")
            source_doc = data.get("source_document")
    except Exception:
        # Fallback javob
        ai_response = "Hozir AI xizmatiga ulanish imkoni yo'q. Iltimos, keyinroq urinib ko'ring."
        source_doc = None

    # AI javobini saqlash
    ai_msg = ChatMessage(session_id=session_id, role="assistant", content=ai_response, source_document=source_doc)
    db.add(ai_msg)
    db.commit()

    return ChatResponse(response=ai_response, source_document=source_doc, session_id=session_id)


@router.get("/history/{session_id}")
def get_history(session_id: int, token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    employee_id = get_current_user(token)
    user = db.query(User).filter(User.employee_id == employee_id).first()
    session = db.query(ChatSession).filter(ChatSession.id == session_id, ChatSession.user_id == user.id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Session topilmadi")
    messages = db.query(ChatMessage).filter(ChatMessage.session_id == session_id).order_by(ChatMessage.created_at).all()
    return {"messages": [{"role": m.role, "content": m.content, "source_document": m.source_document} for m in messages]}
