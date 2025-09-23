"""
Search API endpoints for orchestrating multi-agent searches
"""

from fastapi import APIRouter, HTTPException, BackgroundTasks
from typing import Dict, Any, List, Optional
from pydantic import BaseModel, Field
import asyncio
import time
import uuid

# Import agents
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))))

from adk_agents.orchestrator.agent import orchestrate_search_async, orchestrate_search, plan_agent_tasks
from adk_agents.real_estate_agent.agent import search_real_estate_opportunities
from adk_agents.financial_agent.agent import search_financial_opportunities
from adk_agents.government_agent.agent import search_government_opportunities
from adk_agents.synthesis_agent.agent import synthesize_search_results_async

from app.services.conversation_manager import conversation_manager

router = APIRouter()

class SearchRequest(BaseModel):
    """Search request model"""
    query: str = Field(..., description="Search query")
    sources: Optional[List[str]] = Field(default=[], description="Specific sources to search")
    max_results: Optional[int] = Field(default=20, description="Maximum results to return")

class SearchResponse(BaseModel):
    """Search response model"""
    conversation_id: str
    status: str
    message: str
    agents_involved: List[str]

@router.post("/", response_model=SearchResponse)
async def initiate_search(
    request: SearchRequest,
    background_tasks: BackgroundTasks
):
    """
    Initiate a multi-agent search

    This endpoint triggers the orchestrator agent to coordinate searches
    across real estate, financial, and government data agents.
    """
    try:
        # Generate conversation ID
        conversation_id = f"conv_{uuid.uuid4().hex[:8]}_{int(time.time())}"

        # Initialize conversation in manager
        conversation_manager.create_conversation(conversation_id, request.query)

        # Start orchestration (get task distribution) - use async version
        orchestration_result = await orchestrate_search_async(request.query, request.sources)

        # Update conversation with orchestration plan
        conversation_manager.update_conversation(
            conversation_id,
            status="orchestrated",
            data={"orchestration": orchestration_result}
        )

        # Schedule background execution of agent tasks
        background_tasks.add_task(
            execute_agent_searches,
            conversation_id,
            orchestration_result["agent_tasks"],
            request.query
        )

        return SearchResponse(
            conversation_id=conversation_id,
            status="initiated",
            message=f"Search initiated for: {request.query}",
            agents_involved=list(orchestration_result["agent_tasks"].keys())
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

async def execute_agent_searches(
    conversation_id: str,
    agent_tasks: Dict[str, Any],
    original_query: str
):
    """
    Execute agent searches in background

    This function runs the search agents and synthesis agent,
    updating the conversation status as it progresses.
    """
    try:
        # Notify clients that search is starting
        await conversation_manager.broadcast_update(conversation_id, {
            "type": "search_started",
            "agents": list(agent_tasks.keys()),
            "timestamp": time.time()
        })

        # Execute searches in parallel (simulated)
        agent_results = {}

        # Real Estate Agent
        if "real_estate" in agent_tasks:
            await conversation_manager.broadcast_update(conversation_id, {
                "type": "agent_status",
                "agent": "real_estate",
                "status": "searching"
            })

            re_results = await search_real_estate_opportunities(agent_tasks["real_estate"])
            agent_results["real_estate"] = re_results

            await conversation_manager.broadcast_update(conversation_id, {
                "type": "agent_status",
                "agent": "real_estate",
                "status": "completed",
                "results_count": re_results.get("total_results", 0)
            })

        # Financial/News Agent
        if "financial" in agent_tasks:
            await conversation_manager.broadcast_update(conversation_id, {
                "type": "agent_status",
                "agent": "financial",
                "status": "searching"
            })

            fin_results = await search_financial_opportunities(agent_tasks["financial"])
            agent_results["financial"] = fin_results

            await conversation_manager.broadcast_update(conversation_id, {
                "type": "agent_status",
                "agent": "financial",
                "status": "completed",
                "results_count": fin_results.get("total_results", 0)
            })

        # Government Data Agent
        if "government" in agent_tasks:
            await conversation_manager.broadcast_update(conversation_id, {
                "type": "agent_status",
                "agent": "government",
                "status": "searching"
            })

            gov_results = await search_government_opportunities(agent_tasks["government"])
            agent_results["government"] = gov_results

            await conversation_manager.broadcast_update(conversation_id, {
                "type": "agent_status",
                "agent": "government",
                "status": "completed",
                "results_count": gov_results.get("total_results", 0)
            })

        # Synthesis Agent
        await conversation_manager.broadcast_update(conversation_id, {
            "type": "agent_status",
            "agent": "synthesis",
            "status": "processing"
        })

        synthesis_input = {
            "conversation_id": conversation_id,
            "original_query": original_query,
            **agent_results
        }
        final_report = await synthesize_search_results_async(synthesis_input)

        await conversation_manager.broadcast_update(conversation_id, {
            "type": "agent_status",
            "agent": "synthesis",
            "status": "completed"
        })

        # Update conversation with final results
        conversation_manager.update_conversation(
            conversation_id,
            status="completed",
            data={
                "agent_results": agent_results,
                "final_report": final_report,
                "completed_at": time.time()
            }
        )

        # Notify clients that search is complete
        await conversation_manager.broadcast_update(conversation_id, {
            "type": "search_completed",
            "total_opportunities": len(final_report.get("opportunities", [])),
            "timestamp": time.time()
        })

    except Exception as e:
        # Update conversation with error
        conversation_manager.update_conversation(
            conversation_id,
            status="failed",
            data={"error": str(e)}
        )

        # Notify clients of error
        await conversation_manager.broadcast_update(conversation_id, {
            "type": "error",
            "message": str(e)
        })

@router.get("/{conversation_id}/status")
async def get_search_status(conversation_id: str):
    """Get the current status of a search conversation"""
    conversation = conversation_manager.get_conversation(conversation_id)

    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")

    return {
        "conversation_id": conversation_id,
        "status": conversation.get("status", "unknown"),
        "query": conversation.get("query", ""),
        "created_at": conversation.get("created_at", ""),
        "agents": conversation.get("data", {}).get("orchestration", {}).get("agent_tasks", {})
    }

@router.get("/{conversation_id}/results")
async def get_search_results(conversation_id: str):
    """Get the results of a completed search"""
    conversation = conversation_manager.get_conversation(conversation_id)

    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")

    if conversation.get("status") != "completed":
        return {
            "conversation_id": conversation_id,
            "status": conversation.get("status"),
            "message": "Search not yet completed"
        }

    return {
        "conversation_id": conversation_id,
        "status": "completed",
        "query": conversation.get("query"),
        "final_report": conversation.get("data", {}).get("final_report", {}),
        "opportunities": conversation.get("data", {}).get("final_report", {}).get("opportunities", [])
    }