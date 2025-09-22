"""
Conversation Manager for tracking ADK agent conversations
"""

from typing import Dict, List, Any, Optional
from fastapi import WebSocket
import asyncio
import json
import time
from datetime import datetime

class ConversationManager:
    """Manages ADK conversations and WebSocket clients"""

    def __init__(self):
        # Store conversations in memory (in production, use Redis/Firestore)
        self.conversations: Dict[str, Dict[str, Any]] = {}
        # Store WebSocket clients per conversation
        self.clients: Dict[str, List[WebSocket]] = {}
        # Lock for thread-safe operations
        self.lock = asyncio.Lock()

    def create_conversation(self, conversation_id: str, query: str) -> Dict[str, Any]:
        """Create a new conversation"""
        conversation = {
            "id": conversation_id,
            "query": query,
            "status": "initiated",
            "created_at": datetime.now().isoformat(),
            "updated_at": datetime.now().isoformat(),
            "data": {},
            "agents": {},
            "metrics": {
                "total_results": 0,
                "processing_time": 0,
                "tokens_used": 0,
                "cost": 0.0
            }
        }
        self.conversations[conversation_id] = conversation
        return conversation

    def get_conversation(self, conversation_id: str) -> Optional[Dict[str, Any]]:
        """Get a conversation by ID"""
        return self.conversations.get(conversation_id)

    def update_conversation(
        self,
        conversation_id: str,
        status: Optional[str] = None,
        data: Optional[Dict[str, Any]] = None
    ) -> Optional[Dict[str, Any]]:
        """Update a conversation"""
        conversation = self.conversations.get(conversation_id)
        if not conversation:
            return None

        if status:
            conversation["status"] = status

        if data:
            conversation["data"].update(data)

        conversation["updated_at"] = datetime.now().isoformat()
        return conversation

    def list_conversations(
        self,
        status: Optional[str] = None,
        limit: int = 100
    ) -> List[Dict[str, Any]]:
        """List conversations with optional filtering"""
        conversations = list(self.conversations.values())

        if status:
            conversations = [c for c in conversations if c.get("status") == status]

        # Sort by created_at descending
        conversations.sort(key=lambda x: x.get("created_at", ""), reverse=True)

        return conversations[:limit]

    def add_client(self, conversation_id: str, websocket: WebSocket):
        """Add a WebSocket client to a conversation"""
        if conversation_id not in self.clients:
            self.clients[conversation_id] = []
        self.clients[conversation_id].append(websocket)

    def remove_client(self, conversation_id: str, websocket: WebSocket):
        """Remove a WebSocket client from a conversation"""
        if conversation_id in self.clients:
            if websocket in self.clients[conversation_id]:
                self.clients[conversation_id].remove(websocket)
            if not self.clients[conversation_id]:
                del self.clients[conversation_id]

    async def broadcast_update(self, conversation_id: str, message: Dict[str, Any]):
        """Broadcast an update to all clients watching a conversation"""
        if conversation_id not in self.clients:
            return

        # Add timestamp if not present
        if "timestamp" not in message:
            message["timestamp"] = time.time()

        # Add conversation_id
        message["conversation_id"] = conversation_id

        # Send to all connected clients
        disconnected_clients = []
        for client in self.clients[conversation_id]:
            try:
                await client.send_json(message)
            except Exception as e:
                print(f"Error sending to client: {e}")
                disconnected_clients.append(client)

        # Remove disconnected clients
        for client in disconnected_clients:
            self.remove_client(conversation_id, client)

    def update_agent_status(
        self,
        conversation_id: str,
        agent_id: str,
        status: str,
        data: Optional[Dict[str, Any]] = None
    ):
        """Update the status of a specific agent in a conversation"""
        conversation = self.conversations.get(conversation_id)
        if not conversation:
            return

        if "agents" not in conversation:
            conversation["agents"] = {}

        conversation["agents"][agent_id] = {
            "status": status,
            "updated_at": time.time(),
            **(data or {})
        }

    def get_agent_status(self, conversation_id: str, agent_id: str) -> Optional[Dict[str, Any]]:
        """Get the status of a specific agent in a conversation"""
        conversation = self.conversations.get(conversation_id)
        if not conversation:
            return None

        return conversation.get("agents", {}).get(agent_id)

    def clear_old_conversations(self, max_age_hours: int = 24):
        """Clear conversations older than max_age_hours"""
        current_time = time.time()
        cutoff_time = current_time - (max_age_hours * 3600)

        to_remove = []
        for conv_id, conv in self.conversations.items():
            created_at = conv.get("created_at", "")
            if created_at:
                # Parse ISO format timestamp
                try:
                    created_timestamp = datetime.fromisoformat(created_at).timestamp()
                    if created_timestamp < cutoff_time:
                        to_remove.append(conv_id)
                except:
                    pass

        for conv_id in to_remove:
            del self.conversations[conv_id]
            # Also clean up any remaining WebSocket clients
            if conv_id in self.clients:
                del self.clients[conv_id]

        return len(to_remove)

# Create singleton instance
conversation_manager = ConversationManager()