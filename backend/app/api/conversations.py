"""
Conversation management API endpoints
"""

from fastapi import APIRouter, HTTPException
from typing import List, Optional
from pydantic import BaseModel
from app.services.conversation_manager import conversation_manager

router = APIRouter()

class ConversationResponse(BaseModel):
    """Conversation response model"""
    id: str
    query: str
    status: str
    created_at: str
    updated_at: str
    agents: dict
    metrics: dict

@router.get("/", response_model=List[ConversationResponse])
async def list_conversations(
    status: Optional[str] = None,
    limit: int = 50
):
    """List all conversations with optional status filter"""
    conversations = conversation_manager.list_conversations(status=status, limit=limit)
    return conversations

@router.get("/{conversation_id}", response_model=ConversationResponse)
async def get_conversation(conversation_id: str):
    """Get a specific conversation by ID"""
    conversation = conversation_manager.get_conversation(conversation_id)

    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")

    return conversation

@router.delete("/{conversation_id}")
async def delete_conversation(conversation_id: str):
    """Delete a conversation (admin only)"""
    conversation = conversation_manager.get_conversation(conversation_id)

    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")

    # In production, would actually delete from storage
    # For now, just mark as deleted
    conversation_manager.update_conversation(conversation_id, status="deleted")

    return {"message": f"Conversation {conversation_id} deleted"}

@router.get("/{conversation_id}/agents")
async def get_conversation_agents(conversation_id: str):
    """Get agent statuses for a conversation"""
    conversation = conversation_manager.get_conversation(conversation_id)

    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")

    return {
        "conversation_id": conversation_id,
        "agents": conversation.get("agents", {}),
        "orchestration": conversation.get("data", {}).get("orchestration", {}).get("agent_tasks", {})
    }

@router.post("/cleanup")
async def cleanup_old_conversations(max_age_hours: int = 24):
    """Clean up old conversations"""
    removed_count = conversation_manager.clear_old_conversations(max_age_hours)
    return {
        "message": f"Cleaned up {removed_count} old conversations",
        "max_age_hours": max_age_hours
    }