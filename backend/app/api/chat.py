"""
Chat API endpoints for conversational AI interface
"""

from fastapi import APIRouter, HTTPException, WebSocket, WebSocketDisconnect
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field
from datetime import datetime
import json
import asyncio

from app.services.conversation_manager import conversation_manager

router = APIRouter()

class ChatMessage(BaseModel):
    """Chat message model"""
    content: str
    role: str = Field(default="user", description="Role: user or assistant")
    timestamp: Optional[datetime] = None
    agent: Optional[str] = Field(None, description="Which agent responded")
    metadata: Optional[Dict[str, Any]] = None

class ChatRequest(BaseModel):
    """Chat request model"""
    message: str
    conversation_id: Optional[str] = None
    context: Optional[List[ChatMessage]] = []
    selected_agent: Optional[str] = Field(default="auto", description="Preferred agent for response")

class ChatResponse(BaseModel):
    """Chat response model"""
    message: str
    role: str = "assistant"
    agent: str
    timestamp: datetime
    search_triggered: bool = False
    search_query: Optional[str] = None
    suggested_actions: Optional[List[str]] = []

# Store chat history (in production, use database)
chat_history: Dict[str, List[ChatMessage]] = {}

@router.post("/message", response_model=ChatResponse)
async def process_chat_message(request: ChatRequest):
    """
    Process a chat message and generate AI response

    This endpoint analyzes the user's message and either:
    1. Provides informational response
    2. Triggers a search query
    3. Offers guidance and suggestions
    """

    # Store user message
    if request.conversation_id:
        if request.conversation_id not in chat_history:
            chat_history[request.conversation_id] = []

        chat_history[request.conversation_id].append(ChatMessage(
            content=request.message,
            role="user",
            timestamp=datetime.now()
        ))

    # Analyze message intent
    message_lower = request.message.lower()
    search_keywords = ['find', 'search', 'show', 'look for', 'get', 'list', 'locate', 'identify']

    is_search_query = any(keyword in message_lower for keyword in search_keywords)

    # Generate response based on intent
    if is_search_query:
        # Extract search query
        search_query = extract_search_query(request.message)

        response = ChatResponse(
            message=f"I'll search for '{search_query}' across our real estate, financial, and government data sources. Initiating multi-agent search now...",
            agent="orchestrator",
            timestamp=datetime.now(),
            search_triggered=True,
            search_query=search_query,
            suggested_actions=[
                "View detailed results",
                "Generate PDF report",
                "Refine search criteria",
                "Ask about specific opportunities"
            ]
        )
    elif 'help' in message_lower:
        response = ChatResponse(
            message="""I can help you discover investment opportunities across multiple domains:

**What I can search for:**
• Real estate properties (residential, commercial, industrial)
• LIHTC and affordable housing programs
• Government grants and incentives
• M&A deals and market activity
• Investment trends by region

**How to search:**
Simply describe what you're looking for. For example:
- "Find multifamily properties in Texas"
- "Search for LIHTC opportunities"
- "Show me recent real estate acquisitions"

What type of investment opportunity are you interested in?""",
            agent="assistant",
            timestamp=datetime.now(),
            suggested_actions=[
                "Search for properties",
                "Explore government programs",
                "View market trends"
            ]
        )
    elif 'how' in message_lower and ('work' in message_lower or 'use' in message_lower):
        response = ChatResponse(
            message="""Here's how our platform works:

**1. Multi-Agent Search System**
When you search, I coordinate 5 specialized AI agents:
- **Orchestrator**: Plans and distributes search tasks
- **Real Estate Agent**: Searches property listings and markets
- **Financial Agent**: Finds M&A deals and financial news
- **Government Agent**: Locates HUD, LIHTC, and grant programs
- **Synthesis Agent**: Combines and validates all findings

**2. Comprehensive Analysis**
Each agent searches its specialized data sources and the synthesis agent creates a unified report with confidence scores and investment grades.

**3. Results & Reports**
You receive:
- Ranked opportunities with detailed metrics
- Executive summary and market analysis
- PDF reports for sharing
- Real-time status updates during search

Ready to search for your next investment opportunity?""",
            agent="assistant",
            timestamp=datetime.now(),
            suggested_actions=[
                "Start a new search",
                "View example searches",
                "Learn about data sources"
            ]
        )
    else:
        # General conversational response
        response = ChatResponse(
            message=generate_contextual_response(request.message, request.selected_agent),
            agent=request.selected_agent if request.selected_agent != "auto" else "assistant",
            timestamp=datetime.now(),
            suggested_actions=get_suggested_actions(request.message)
        )

    # Store assistant response
    if request.conversation_id:
        chat_history[request.conversation_id].append(ChatMessage(
            content=response.message,
            role="assistant",
            timestamp=response.timestamp,
            agent=response.agent
        ))

    return response

def extract_search_query(message: str) -> str:
    """Extract the actual search query from a natural language message"""
    # Remove common search prefixes
    search_prefixes = [
        'find', 'search for', 'show me', 'look for', 'get', 'list',
        'locate', 'identify', 'can you find', 'please search',
        'i want to find', 'i need', 'looking for'
    ]

    query = message.lower()
    for prefix in search_prefixes:
        if query.startswith(prefix):
            query = query[len(prefix):].strip()
            break

    # Clean up the query
    query = query.strip('.,!?')

    # Capitalize first letter of each word for better presentation
    return ' '.join(word.capitalize() for word in query.split())

def generate_contextual_response(message: str, agent: str) -> str:
    """Generate a contextual response based on the message and selected agent"""

    if agent == "real_estate":
        return f"""As a real estate specialist, I can help you find:
• Commercial properties (office, retail, industrial)
• Multifamily residential opportunities
• Development sites and land
• REITs and property funds

What specific type of real estate investment are you interested in?"""

    elif agent == "financial":
        return f"""As a financial markets specialist, I can provide information on:
• Recent M&A activity in real estate
• Market trends and valuations
• Investment fund opportunities
• Financial analysis of deals

What financial aspect would you like to explore?"""

    elif agent == "government":
        return f"""As a government programs specialist, I can find:
• HUD financing programs
• LIHTC tax credit opportunities
• State and local incentives
• Affordable housing initiatives

Which government programs interest you?"""

    else:
        # Default assistant response
        return f"""I understand you're asking about: "{message}"

I can help you search for investment opportunities or provide information about our platform. Would you like to:
1. Search for specific opportunities
2. Learn more about our agents and capabilities
3. Get help with using the platform

What would you prefer?"""

def get_suggested_actions(message: str) -> List[str]:
    """Get suggested actions based on the message content"""
    message_lower = message.lower()

    if 'report' in message_lower:
        return ["Generate PDF report", "View recent reports", "Customize report settings"]
    elif 'save' in message_lower or 'bookmark' in message_lower:
        return ["View saved opportunities", "Manage bookmarks", "Export saved items"]
    elif 'filter' in message_lower or 'refine' in message_lower:
        return ["Add location filter", "Set price range", "Filter by property type"]
    else:
        return ["Start new search", "View recent searches", "Get help"]

@router.get("/history/{conversation_id}")
async def get_chat_history(conversation_id: str, limit: int = 50):
    """Get chat history for a conversation"""

    history = chat_history.get(conversation_id, [])

    # Return last N messages
    return {
        "conversation_id": conversation_id,
        "messages": history[-limit:] if len(history) > limit else history,
        "total_messages": len(history)
    }

@router.delete("/history/{conversation_id}")
async def clear_chat_history(conversation_id: str):
    """Clear chat history for a conversation"""

    if conversation_id in chat_history:
        del chat_history[conversation_id]
        return {"message": f"Chat history cleared for conversation {conversation_id}"}
    else:
        raise HTTPException(status_code=404, detail="Conversation not found")

@router.websocket("/ws/{conversation_id}")
async def websocket_chat(websocket: WebSocket, conversation_id: str):
    """WebSocket endpoint for real-time chat"""
    await websocket.accept()

    try:
        # Send welcome message
        await websocket.send_json({
            "type": "connected",
            "message": "Connected to AI chat assistant",
            "timestamp": datetime.now().isoformat()
        })

        while True:
            # Receive message from client
            data = await websocket.receive_json()

            # Process the message
            request = ChatRequest(
                message=data.get("message", ""),
                conversation_id=conversation_id,
                selected_agent=data.get("agent", "auto")
            )

            # Send typing indicator
            await websocket.send_json({
                "type": "typing",
                "agent": request.selected_agent
            })

            # Simulate processing time
            await asyncio.sleep(1)

            # Process and get response
            response = await process_chat_message(request)

            # Send response
            await websocket.send_json({
                "type": "message",
                "content": response.message,
                "agent": response.agent,
                "timestamp": response.timestamp.isoformat(),
                "search_triggered": response.search_triggered,
                "search_query": response.search_query,
                "suggested_actions": response.suggested_actions
            })

    except WebSocketDisconnect:
        # Clean up on disconnect
        pass
    except Exception as e:
        await websocket.send_json({
            "type": "error",
            "message": str(e)
        })
        await websocket.close()

@router.get("/suggestions")
async def get_chat_suggestions():
    """Get suggested prompts for users"""

    return {
        "categories": {
            "property_search": {
                "title": "Property Search",
                "prompts": [
                    "Find multifamily properties in Los Angeles",
                    "Search for office buildings in New York",
                    "Show me industrial properties in Texas",
                    "Look for retail spaces in Florida"
                ]
            },
            "government_programs": {
                "title": "Government Programs",
                "prompts": [
                    "Find LIHTC opportunities",
                    "Search for HUD programs",
                    "Show affordable housing incentives",
                    "List government grants for development"
                ]
            },
            "market_analysis": {
                "title": "Market Analysis",
                "prompts": [
                    "Recent real estate M&A deals",
                    "Market trends in California",
                    "Investment opportunities in renewable energy",
                    "Commercial property market analysis"
                ]
            },
            "help": {
                "title": "Help & Information",
                "prompts": [
                    "How does this platform work?",
                    "What data sources do you use?",
                    "How do I generate a report?",
                    "Explain the agent system"
                ]
            }
        }
    }