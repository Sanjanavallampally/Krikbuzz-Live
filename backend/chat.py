from fastapi import APIRouter, Depends, HTTPException, WebSocket, WebSocketDisconnect
from sqlalchemy.orm import Session
from pydantic import BaseModel, Field
from backend.database import get_db, SessionLocal
from backend.models import User, ChatMessage
from backend.ai_features import ask_gemini
router = APIRouter(
    prefix="/chat",
    tags=["Fan Chat"]
)
class ConnectionManager:
    def __init__(self):
        self.active_connections = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)

    async def broadcast(self, message):
        for connection in self.active_connections.copy():
            try:
                await connection.send_json(message)
            except Exception:
                self.disconnect(connection)
manager = ConnectionManager()
class ChatMessageCreate(BaseModel):
    user_id: int
    message: str = Field(min_length=1, max_length=500)
def moderate_message(message):
    prompt = f"""
You are a content moderator for a cricket fan chat application.

Review this message:
"{message}"

Rules:
1. Block abusive language and personal insults.
2. Block hate speech and threats.
3. Block harassment and harmful content.
4. Allow normal cricket discussion and disagreements.
5. Allow friendly jokes and sports criticism.

Reply with exactly one word:
APPROVED or BLOCKED.
"""

    try:
        result = ask_gemini(prompt)

        print("Moderation AI response:", repr(result))

        if not result:
            return "blocked"

        result = result.strip().upper()

        if result == "APPROVED":
            return "approved"

        if result == "BLOCKED":
            return "blocked"

        print("Unexpected moderation response:", result)
        return "blocked"

    except Exception as error:
        import traceback
        print("AI Moderation Error:", repr(error))
        traceback.print_exc()
        return "blocked"
@router.post("/send")
def send_message(
    data: ChatMessageCreate,
    db: Session = Depends(get_db)
):
    user = db.query(User).filter(
        User.id == data.user_id
    ).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    status = moderate_message(data.message)
    if status == "blocked":
        raise HTTPException(status_code=400, detail="Message blocked")
    chat = ChatMessage(
        user_id=data.user_id,
        message=data.message,
        status=status
    )
    db.add(chat)
    db.commit()
    db.refresh(chat)
    return {
        "message": "Message sent successfully",
        "username": user.name,
        "chat_message": chat.message,
        "status": chat.status
    }
@router.get("/messages")
def get_messages(db: Session = Depends(get_db)):
    messages = (
        db.query(ChatMessage, User.name)
        .join(User, ChatMessage.user_id == User.id)
        .filter(ChatMessage.status == "approved")
        .order_by(ChatMessage.id.desc())
        .limit(50)
        .all()
    )
    return [
        {
            "username": name,
            "message": chat.message
        }
        for chat, name in reversed(messages)
    ]
@router.websocket("/ws")
async def chat_websocket(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        while True:
            data = await websocket.receive_json()
            user_id = data.get("user_id")
            message = data.get("message", "").strip()
            if not isinstance(user_id, int) or not message or len(message) > 500:
                await websocket.send_json({
                    "error": "Invalid user ID or message"
                })
                continue
            if moderate_message(message) == "blocked":
                await websocket.send_json({
                    "error": "Message blocked by moderation"
                })
                continue
            db = SessionLocal()
            try:
                user = db.query(User).filter(User.id == user_id).first()
                if not user:
                    await websocket.send_json({
                        "error": "User not found"
                    })
                    continue
                chat = ChatMessage(
                    user_id=user_id,
                    message=message,
                    status="approved"
                )
                db.add(chat)
                db.commit()
                chat_data = {
                    "username": user.name,
                    "message": message
                }
            finally:
                db.close()
            await manager.broadcast(chat_data)
    except WebSocketDisconnect:
        manager.disconnect(websocket)