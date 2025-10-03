from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from app.services.conversation_agent import conversation_agent
from app.services.knowledge_graph import kg_service
from typing import List, Dict, Any
import logging

logger = logging.getLogger(__name__)

router = APIRouter()

class ChatMessage(BaseModel):
    message: str
    user_id: str = "default_user"

class ChatResponse(BaseModel):
    response: str
    context: List[Dict[str, Any]]
    entities: List[Dict[str, str]]
    memory_id: str

@router.post("/chat", response_model=ChatResponse)
async def chat(message: ChatMessage):
    """Process a chat message and return response with context"""
    try:
        result = await conversation_agent.process_message(message.message)
        return ChatResponse(
            response=result["response"],
            context=result["context"],
            entities=result["entities"],
            memory_id=result["memory_id"]
        )
    except Exception as e:
        logger.error(f"Chat error: {e}")
        raise HTTPException(status_code=500, detail="Failed to process message")

@router.get("/chat/history")
async def get_chat_history(limit: int = 20):
    """Get recent chat history"""
    try:
        query = """
        MATCH (m:Memory)
        RETURN m.id as id, m.content as content, m.timestamp as timestamp
        ORDER BY m.timestamp DESC
        LIMIT $limit
        """
        result = kg_service.db.execute_query(query, {"limit": limit})
        return {"history": result}
    except Exception as e:
        logger.error(f"Failed to get chat history: {e}")
        raise HTTPException(status_code=500, detail="Failed to retrieve chat history")