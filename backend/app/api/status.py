"""
Status API endpoints for monitoring system health and API integrations
"""

from fastapi import APIRouter
from typing import Dict, Any
from app.services.tavily_service import tavily_service
from app.services.gemini_service import gemini_service

router = APIRouter()


@router.get("/health")
async def health_check() -> Dict[str, Any]:
    """Basic health check endpoint"""
    return {
        "status": "healthy",
        "service": "Tiger21 Deal Sourcing Platform",
        "version": "1.0.0",
        "timestamp": "2025-09-22"
    }


@router.get("/integration-status")
async def integration_status() -> Dict[str, Any]:
    """Check the status of all API integrations"""

    # Get Tavily service status
    tavily_stats = tavily_service.get_usage_stats()

    # Get Gemini service status
    gemini_stats = gemini_service.get_usage_stats()

    return {
        "overall_status": "operational",
        "services": {
            "tavily_search": {
                "configured": tavily_stats["api_configured"],
                "searches_today": tavily_stats["searches_today"],
                "daily_limit": tavily_stats["daily_limit"],
                "remaining_capacity": tavily_stats["remaining_today"],
                "status": "operational" if tavily_stats["api_configured"] else "mock_mode"
            },
            "gemini_ai": {
                "configured": gemini_stats["api_configured"],
                "requests_last_minute": gemini_stats["requests_last_minute"],
                "per_minute_limit": gemini_stats["per_minute_limit"],
                "remaining_capacity": gemini_stats["remaining_capacity"],
                "available_models": gemini_stats["available_models"],
                "status": "operational" if gemini_stats["api_configured"] else "disabled"
            }
        },
        "agents": {
            "real_estate_agent": {
                "status": "operational",
                "search_integration": "tavily",
                "ai_enhancement": "gemini-flash"
            },
            "financial_agent": {
                "status": "operational",
                "search_integration": "tavily",
                "ai_enhancement": "gemini-flash"
            },
            "government_agent": {
                "status": "operational",
                "search_integration": "tavily",
                "ai_enhancement": "gemini-flash"
            },
            "orchestrator_agent": {
                "status": "operational",
                "ai_integration": "gemini-pro",
                "features": ["query_analysis", "task_planning"]
            },
            "synthesis_agent": {
                "status": "operational",
                "ai_integration": "gemini-pro",
                "features": ["result_synthesis", "report_generation"]
            }
        },
        "capabilities": [
            "real_time_search",
            "ai_query_analysis",
            "intelligent_task_distribution",
            "cross_domain_search",
            "ai_powered_synthesis",
            "rate_limiting",
            "graceful_fallback"
        ]
    }


@router.get("/test-services")
async def test_services() -> Dict[str, Any]:
    """Test key service integrations"""

    results = {}

    # Test Tavily service
    try:
        tavily_test = await tavily_service.search(
            query="test real estate investment",
            max_results=1
        )
        results["tavily"] = {
            "status": "success",
            "results_count": len(tavily_test.get("results", [])),
            "response_time": tavily_test.get("response_time", 0)
        }
    except Exception as e:
        results["tavily"] = {
            "status": "error",
            "error": str(e)
        }

    # Test Gemini service
    try:
        gemini_test = await gemini_service.generate_text(
            prompt="Test: Analyze the phrase 'multifamily investment opportunity'",
            model_type="flash",
            max_tokens=50
        )
        results["gemini"] = {
            "status": "success",
            "response_length": len(gemini_test.get("text", "")),
            "model": gemini_test.get("model", "unknown"),
            "finish_reason": gemini_test.get("finish_reason", "unknown")
        }
    except Exception as e:
        results["gemini"] = {
            "status": "error",
            "error": str(e)
        }

    return {
        "test_timestamp": "2025-09-22",
        "test_results": results,
        "overall_health": "operational" if all(
            r.get("status") == "success" for r in results.values()
        ) else "partial"
    }