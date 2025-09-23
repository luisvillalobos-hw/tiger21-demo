"""
FastAPI Backend for Tiger21 Deal Sourcing Platform
Main application entry point with ADK agent integration
"""

from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import uvicorn
import os
import sys
from typing import Dict, List, Any
import asyncio
import json
from datetime import datetime
import socketio

# Add parent directory to path to import ADK agents
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Import our ADK agents
from adk_agents.orchestrator.agent import orchestrate_search
from adk_agents.real_estate_agent.agent import search_real_estate_opportunities
from adk_agents.financial_agent.agent import search_financial_opportunities
from adk_agents.government_agent.agent import search_government_opportunities
from adk_agents.synthesis_agent.agent import synthesize_search_results

# Import API routers
from app.api import search, conversations, opportunities, reports, chat, status
from app.core.config import settings
from app.services.conversation_manager import ConversationManager

# Initialize conversation manager
conversation_manager = ConversationManager()

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup and shutdown events"""
    print("🚀 Starting Tiger21 Deal Sourcing Backend...")
    print(f"Environment: {settings.ENVIRONMENT}")
    print(f"ADK Agents: Loaded successfully")
    yield
    print("👋 Shutting down...")

# Create FastAPI app
app = FastAPI(
    title="Tiger21 Deal Sourcing API",
    description="ADK Multi-Agent Deal Sourcing Platform",
    version="1.0.0",
    lifespan=lifespan
)

# Create Socket.IO server
sio = socketio.AsyncServer(
    async_mode='asgi',
    cors_allowed_origins=["http://localhost:3000", "http://localhost:3001", "*"],
    logger=True,
    engineio_logger=True
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:3001", "*"],  # Allow all for Docker
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Combine FastAPI and Socket.IO
socket_app = socketio.ASGIApp(sio, app)

# Include routers
app.include_router(search.router, prefix="/api/search", tags=["search"])
app.include_router(conversations.router, prefix="/api/conversations", tags=["conversations"])
app.include_router(opportunities.router, prefix="/api/opportunities", tags=["opportunities"])
app.include_router(reports.router, prefix="/api/reports", tags=["reports"])
app.include_router(chat.router, prefix="/api/chat", tags=["chat"])
app.include_router(status.router, prefix="/api/status", tags=["status"])

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Tiger21 Deal Sourcing API",
        "version": "1.0.0",
        "agents": [
            "orchestrator",
            "real_estate",
            "financial_news",
            "government_data",
            "synthesis"
        ]
    }

@app.get("/api/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "environment": settings.ENVIRONMENT,
        "agents_loaded": True
    }

@app.get("/api/agents/status")
async def get_agents_status():
    """Get status of all ADK agents"""
    return {
        "agents": [
            {
                "id": "orchestrator",
                "name": "Orchestrator Agent",
                "model": "gemini-1.5-pro",
                "status": "ready",
                "type": "orchestrator"
            },
            {
                "id": "real_estate",
                "name": "Real Estate Search Agent",
                "model": "gemini-1.5-flash",
                "status": "ready",
                "type": "search_specialist"
            },
            {
                "id": "financial_news",
                "name": "Financial/News Agent",
                "model": "gemini-1.5-flash",
                "status": "ready",
                "type": "search_specialist"
            },
            {
                "id": "government_data",
                "name": "Government Data Agent",
                "model": "gemini-1.5-flash",
                "status": "ready",
                "type": "search_specialist"
            },
            {
                "id": "synthesis",
                "name": "Synthesis Agent",
                "model": "gemini-1.5-pro",
                "status": "ready",
                "type": "synthesizer"
            }
        ],
        "total_agents": 5,
        "all_ready": True
    }

# WebSocket endpoint for real-time conversation updates
@app.websocket("/ws/conversation/{conversation_id}")
async def websocket_conversation(websocket: WebSocket, conversation_id: str):
    """WebSocket for real-time conversation updates"""
    await websocket.accept()

    try:
        # Add websocket to conversation manager
        conversation_manager.add_client(conversation_id, websocket)

        # Send initial status
        await websocket.send_json({
            "type": "connection",
            "status": "connected",
            "conversation_id": conversation_id
        })

        # Keep connection alive
        while True:
            # Wait for messages from client
            data = await websocket.receive_text()

            # Echo back for now (in production, handle client messages)
            await websocket.send_json({
                "type": "echo",
                "data": data
            })

    except WebSocketDisconnect:
        # Remove websocket from conversation manager
        conversation_manager.remove_client(conversation_id, websocket)
    except Exception as e:
        print(f"WebSocket error: {e}")
        conversation_manager.remove_client(conversation_id, websocket)

# Socket.IO event handlers
@sio.event
async def connect(sid, environ):
    print(f"Client {sid} connected")

@sio.event
async def disconnect(sid):
    print(f"Client {sid} disconnected")

@sio.event
async def agent_update(sid, data):
    """Handle agent status updates"""
    print(f"Agent update from {sid}: {data}")
    # Broadcast to all clients
    await sio.emit('agent_update', data)

@sio.event
async def search_complete(sid, data):
    """Handle search completion"""
    print(f"Search complete from {sid}: {data}")
    # Broadcast to all clients
    await sio.emit('search_complete', data)

if __name__ == "__main__":
    # Run the server with Socket.IO
    uvicorn.run(
        "main:socket_app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )