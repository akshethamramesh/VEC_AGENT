
from fastapi import FastAPI
from pydantic import BaseModel
from typing import Dict, List

from app.ai_brain import get_ai_response

app = FastAPI(
    title="VEC VoiceConnect AI",
    description="AI-powered college admission enquiry assistant",
    version="1.0"
)

# Temporary conversation memory
conversations: Dict[str, List[dict]] = {}


class ChatRequest(BaseModel):
    message: str
    session_id: str = "default"


@app.get("/")
async def home():
    return {
        "status": "online",
        "message": "VEC VoiceConnect AI is running!"
    }


@app.post("/chat")
async def chat(request: ChatRequest):

    session_id = request.session_id

    if session_id not in conversations:
        conversations[session_id] = []

    history = conversations[session_id]

    answer = await get_ai_response(
        request.message,
        history
    )

    history.append({
        "role": "user",
        "content": request.message
    })

    history.append({
        "role": "assistant",
        "content": answer
    })

    return {
        "session_id": session_id,
        "user_message": request.message,
        "ai_response": answer
    }


@app.delete("/chat/{session_id}")
async def clear_chat(session_id: str):

    conversations.pop(session_id, None)

    return {
        "message": "Conversation memory cleared!"
    }
