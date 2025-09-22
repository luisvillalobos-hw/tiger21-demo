"""
Opportunities API endpoints for managing discovered investment opportunities
"""

from fastapi import APIRouter, HTTPException, Query
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field
from datetime import datetime
from app.services.conversation_manager import conversation_manager

router = APIRouter()

class OpportunityResponse(BaseModel):
    """Opportunity response model"""
    id: str
    title: str
    summary: str
    source_url: str
    source_domain: str
    discovering_agent: str
    confidence_score: float
    composite_score: Optional[float] = None
    investment_grade: Optional[str] = None
    data_source_type: str
    timestamp: str

class OpportunityFilter(BaseModel):
    """Opportunity filter model"""
    min_confidence: Optional[float] = Field(None, ge=0, le=1)
    investment_grade: Optional[str] = None
    discovering_agent: Optional[str] = None
    source_type: Optional[str] = None

@router.get("/", response_model=List[OpportunityResponse])
async def list_opportunities(
    conversation_id: Optional[str] = Query(None, description="Filter by conversation ID"),
    min_confidence: Optional[float] = Query(None, ge=0, le=1, description="Minimum confidence score"),
    investment_grade: Optional[str] = Query(None, description="Investment grade filter"),
    discovering_agent: Optional[str] = Query(None, description="Filter by discovering agent"),
    limit: int = Query(50, le=100, description="Maximum number of results")
):
    """
    List opportunities from completed searches

    Filters can be applied to narrow down results.
    """
    opportunities = []

    if conversation_id:
        # Get opportunities from specific conversation
        conversation = conversation_manager.get_conversation(conversation_id)
        if not conversation:
            raise HTTPException(status_code=404, detail="Conversation not found")

        if conversation.get("status") != "completed":
            return []

        opps = conversation.get("data", {}).get("final_report", {}).get("opportunities", [])
        opportunities.extend(opps)
    else:
        # Get opportunities from all completed conversations
        conversations = conversation_manager.list_conversations(status="completed", limit=20)
        for conv in conversations:
            opps = conv.get("data", {}).get("final_report", {}).get("opportunities", [])
            opportunities.extend(opps)

    # Apply filters
    filtered_opps = []
    for opp in opportunities:
        if min_confidence and opp.get("confidence_score", 0) < min_confidence:
            continue
        if investment_grade and opp.get("investment_grade") != investment_grade:
            continue
        if discovering_agent and opp.get("discovering_agent") != discovering_agent:
            continue

        # Format for response
        formatted_opp = {
            "id": opp.get("id", f"opp_{hash(str(opp))}"),
            "title": opp.get("title", "Untitled"),
            "summary": opp.get("content", opp.get("summary", "")),
            "source_url": opp.get("url", opp.get("source_url", "")),
            "source_domain": opp.get("domain", opp.get("source_domain", "")),
            "discovering_agent": opp.get("discovering_agent", "Unknown"),
            "confidence_score": opp.get("confidence_score", 0),
            "composite_score": opp.get("composite_score"),
            "investment_grade": opp.get("investment_grade"),
            "data_source_type": opp.get("data_source_type", "unknown"),
            "timestamp": opp.get("timestamp", datetime.now().isoformat())
        }
        filtered_opps.append(formatted_opp)

    # Sort by composite score if available, otherwise by confidence
    filtered_opps.sort(
        key=lambda x: x.get("composite_score") or x.get("confidence_score", 0),
        reverse=True
    )

    return filtered_opps[:limit]

@router.get("/{opportunity_id}", response_model=Dict[str, Any])
async def get_opportunity(opportunity_id: str, conversation_id: str):
    """Get detailed information about a specific opportunity"""
    conversation = conversation_manager.get_conversation(conversation_id)

    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")

    opportunities = conversation.get("data", {}).get("final_report", {}).get("opportunities", [])

    for opp in opportunities:
        if str(opp.get("id")) == opportunity_id or f"opp_{hash(str(opp))}" == opportunity_id:
            return opp

    raise HTTPException(status_code=404, detail="Opportunity not found")

@router.post("/{opportunity_id}/bookmark")
async def bookmark_opportunity(opportunity_id: str, conversation_id: str):
    """Bookmark an opportunity for later review"""
    # In production, this would save to database
    # For now, just return success
    return {
        "message": f"Opportunity {opportunity_id} bookmarked",
        "opportunity_id": opportunity_id,
        "conversation_id": conversation_id,
        "bookmarked": True
    }

@router.post("/{opportunity_id}/dismiss")
async def dismiss_opportunity(opportunity_id: str, conversation_id: str):
    """Dismiss an opportunity from consideration"""
    # In production, this would update database
    return {
        "message": f"Opportunity {opportunity_id} dismissed",
        "opportunity_id": opportunity_id,
        "conversation_id": conversation_id,
        "dismissed": True
    }

@router.get("/stats/summary")
async def get_opportunities_summary():
    """Get summary statistics of all opportunities"""
    all_opportunities = []
    conversations = conversation_manager.list_conversations(status="completed", limit=50)

    for conv in conversations:
        opps = conv.get("data", {}).get("final_report", {}).get("opportunities", [])
        all_opportunities.extend(opps)

    # Calculate statistics
    total_opps = len(all_opportunities)
    if total_opps == 0:
        return {
            "total_opportunities": 0,
            "average_confidence": 0,
            "investment_grades": {},
            "by_agent": {},
            "by_source_type": {}
        }

    avg_confidence = sum(opp.get("confidence_score", 0) for opp in all_opportunities) / total_opps

    # Group by investment grade
    investment_grades = {}
    for opp in all_opportunities:
        grade = opp.get("investment_grade", "Unknown")
        investment_grades[grade] = investment_grades.get(grade, 0) + 1

    # Group by agent
    by_agent = {}
    for opp in all_opportunities:
        agent = opp.get("discovering_agent", "Unknown")
        by_agent[agent] = by_agent.get(agent, 0) + 1

    # Group by source type
    by_source = {}
    for opp in all_opportunities:
        source = opp.get("data_source_type", "unknown")
        by_source[source] = by_source.get(source, 0) + 1

    return {
        "total_opportunities": total_opps,
        "average_confidence": round(avg_confidence, 3),
        "investment_grades": investment_grades,
        "by_agent": by_agent,
        "by_source_type": by_source
    }