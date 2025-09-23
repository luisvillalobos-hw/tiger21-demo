"""
Orchestrator Agent for Deal Sourcing Platform
Coordinates search across multiple specialized agents
"""

import os
import json
import time
import asyncio
from typing import Dict, List, Any, Optional
import requests
from dotenv import load_dotenv
import sys

# Add backend to path for service imports
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..', 'backend'))
from app.services.gemini_service import gemini_service

load_dotenv()

class TavilySearchTool:
    """Tool for searching across multiple platforms using Tavily API"""

    def __init__(self):
        self.api_key = os.getenv('TAVILY_API_KEY')
        self.base_url = "https://api.tavily.com"

    def search(
        self,
        query: str,
        domains: List[str] = None,
        max_results: int = 10
    ) -> Dict[str, Any]:
        """
        Search using Tavily API

        Args:
            query: Search query
            domains: List of domains to search within
            max_results: Maximum number of results

        Returns:
            Dictionary containing search results
        """
        if not self.api_key:
            # Return mock data for development
            return self._get_mock_results(query, domains)

        try:
            payload = {
                "api_key": self.api_key,
                "query": query,
                "max_results": max_results,
                "search_depth": "basic",
                "include_answer": False,
                "include_images": False
            }

            if domains:
                payload["include_domains"] = domains

            response = requests.post(
                f"{self.base_url}/search",
                json=payload,
                timeout=30
            )
            response.raise_for_status()

            return response.json()

        except Exception as e:
            print(f"Tavily API error: {e}")
            return self._get_mock_results(query, domains)

    def _get_mock_results(self, query: str, domains: List[str]) -> Dict[str, Any]:
        """Generate mock results for development"""
        mock_results = [
            {
                "title": f"Sample Property Listing - {query}",
                "url": "https://loopnet.com/sample-listing-123",
                "content": f"A sample multifamily property listing related to {query}. This property offers excellent investment potential.",
                "score": 0.85,
                "published_date": "2024-01-15T10:00:00Z"
            },
            {
                "title": f"Investment Opportunity - {query}",
                "url": "https://bizjournals.com/sample-article-456",
                "content": f"Business news article about investment opportunities related to {query}. Market analysis shows strong growth potential.",
                "score": 0.78,
                "published_date": "2024-01-14T15:30:00Z"
            }
        ]

        return {
            "query": query,
            "results": mock_results
        }


async def orchestrate_search_async(query: str, sources: List[str] = None) -> Dict[str, Any]:
    """
    Async orchestrator function that uses Gemini AI for intelligent query analysis
    and task distribution to specialized agents

    Args:
        query: User search query
        sources: Optional list of source types to search

    Returns:
        Dictionary containing conversation metadata and task distribution
    """
    print(f"🎯 Orchestrator: Starting AI-powered search orchestration for '{query}'")

    # Create conversation ID for tracking
    conversation_id = f"conv_{int(time.time())}_{hash(query) % 10000}"

    # Use Gemini to analyze the query and determine optimal search strategy
    query_analysis = await gemini_service.analyze_query(query)

    print(f"🧠 AI Analysis: Intent='{query_analysis.get('intent')}', Confidence={query_analysis.get('confidence', 0):.2f}")

    # Plan agent tasks based on AI analysis
    agent_tasks = plan_agent_tasks_ai(query, query_analysis, sources or [])

    # Distribute tasks to specialized agents (simulated ADK message passing)
    task_distribution = {}

    for task in agent_tasks:
        print(f"📤 AI-Optimized Distribution to {task['agent_name']}: {task['description']}")

        # Create agent-specific search instruction with AI enhancement
        task_distribution[task['agent_type']] = {
            "agent_name": task['agent_name'],
            "query": query,
            "enhanced_query": task['enhanced_query'],
            "target_domains": task['target_domains'],
            "max_results": task['max_results'],
            "specialization": task['specialization'],
            "conversation_id": conversation_id,
            "status": "distributed",
            "ai_confidence": query_analysis.get('confidence', 0.5),
            "priority_score": task.get('priority_score', 0.5)
        }

    return {
        "conversation_id": conversation_id,
        "query": query,
        "orchestration_status": "tasks_distributed",
        "agent_tasks": task_distribution,
        "next_step": "agents_execute_searches",
        "total_agents": len(agent_tasks),
        "timestamp": time.time(),
        "ai_analysis": query_analysis
    }

def orchestrate_search(query: str, sources: List[str] = None) -> Dict[str, Any]:
    """
    Synchronous wrapper for the async orchestrator function
    """
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    try:
        return loop.run_until_complete(orchestrate_search_async(query, sources))
    finally:
        loop.close()


def plan_agent_tasks_ai(query: str, ai_analysis: Dict[str, Any], sources: List[str]) -> List[Dict[str, Any]]:
    """
    AI-powered agent task planning based on Gemini analysis

    Args:
        query: Search query
        ai_analysis: AI analysis of the query
        sources: Requested source types

    Returns:
        List of optimized agent task definitions
    """
    tasks = []

    # Extract AI insights
    entities = ai_analysis.get('entities', {})
    agent_assignment = ai_analysis.get('agent_assignment', {})
    search_strategy = ai_analysis.get('search_strategy', {})

    # Get priority order from AI
    priority_order = agent_assignment.get('priority_order', ['real_estate', 'financial', 'government'])

    # Enhanced search terms from AI
    enhanced_terms = search_strategy.get('search_terms', [query])[0] if search_strategy.get('search_terms') else query

    # Real Estate Agent - enhanced with AI insights
    if agent_assignment.get('real_estate', True) or 'real_estate' in sources:
        property_types = entities.get('property_types', [])
        locations = entities.get('locations', [])

        # AI-enhanced search terms
        re_enhanced = f"{enhanced_terms}"
        if property_types:
            re_enhanced += f" {' '.join(property_types)}"
        if locations:
            re_enhanced += f" {' '.join(locations)}"

        tasks.append({
            "agent_name": "Real Estate Agent",
            "agent_type": "real_estate",
            "description": f"Search commercial real estate for: {enhanced_terms}",
            "enhanced_query": re_enhanced,
            "target_domains": [
                "loopnet.com", "crexi.com", "realtor.com",
                "commercial.realtor.com", "reonomy.com"
            ],
            "max_results": 10,
            "specialization": "Commercial properties and investment listings",
            "priority_score": 1.0 if 'real_estate' == priority_order[0] else 0.8,
            "ai_focus": property_types + locations
        })

    # Financial Agent - enhanced with AI insights
    if agent_assignment.get('financial', True) or 'financial' in sources:
        financial_metrics = entities.get('financial_metrics', [])

        fin_enhanced = f"{enhanced_terms} investment deals financing"
        if financial_metrics:
            fin_enhanced += f" {' '.join(financial_metrics)}"

        tasks.append({
            "agent_name": "Financial/News Agent",
            "agent_type": "financial",
            "description": f"Search financial news and deals for: {enhanced_terms}",
            "enhanced_query": fin_enhanced,
            "target_domains": [
                "sec.gov", "reuters.com", "bloomberg.com", "wsj.com",
                "globest.com", "bisnow.com", "marketwatch.com"
            ],
            "max_results": 8,
            "specialization": "M&A deals and financial news",
            "priority_score": 1.0 if 'financial' == priority_order[0] else 0.7,
            "ai_focus": financial_metrics
        })

    # Government Agent - DISABLED (causing false reports and issues)
    if False and (agent_assignment.get('government', True) or 'government' in sources):
        investment_focus = entities.get('investment_focus', [])

        gov_enhanced = f"{enhanced_terms} affordable housing tax credits"
        if 'lihtc' in query.lower() or 'affordable' in query.lower():
            gov_enhanced += " LIHTC low income housing"

        tasks.append({
            "agent_name": "Government Data Agent",
            "agent_type": "government",
            "description": f"Search government programs for: {enhanced_terms}",
            "enhanced_query": gov_enhanced,
            "target_domains": [
                "hud.gov", "treasury.gov", "sba.gov", "usda.gov",
                "fanniemae.com", "freddiemac.com"
            ],
            "max_results": 6,
            "specialization": "HUD programs and affordable housing funding",
            "priority_score": 1.0 if 'government' == priority_order[0] else 0.6,
            "ai_focus": investment_focus
        })

    # Sort by priority score (AI-determined)
    tasks.sort(key=lambda x: x.get('priority_score', 0), reverse=True)

    return tasks

def plan_agent_tasks(query: str, sources: List[str]) -> List[Dict[str, Any]]:
    """
    Plan which agents should execute based on query and sources

    Args:
        query: Search query
        sources: Requested source types

    Returns:
        List of agent task definitions
    """
    tasks = []

    # Real Estate Agent - always include for property-related searches
    if is_real_estate_query(query) or 'real_estate' in sources or not sources:
        tasks.append({
            "agent_name": "Real Estate Agent",
            "agent_type": "real_estate",
            "description": "Searching property listings and real estate platforms",
            "target_domains": ["loopnet.com", "crexi.com", "realtor.com", "commercialcafe.com"],
            "additional_terms": "multifamily office retail industrial property acquisition listing",
            "specialization": "Commercial real estate and investment properties",
            "max_results": 8
        })

    # Financial/News Agent - for deals and financial news
    if is_financial_query(query) or 'financial' in sources or not sources:
        tasks.append({
            "agent_name": "Financial/News Agent",
            "agent_type": "financial",
            "description": "Searching financial news and deal announcements",
            "target_domains": ["bizjournals.com", "sec.gov", "reuters.com", "bloomberg.com", "wsj.com"],
            "additional_terms": "acquisition merger funding investment partnership deal",
            "specialization": "Financial deals and M&A activity",
            "max_results": 8
        })

    # Government Data Agent - DISABLED (causing false reports and issues)
    if False and (is_government_query(query) or 'government' in sources or not sources):
        tasks.append({
            "agent_name": "Government Data Agent",
            "agent_type": "government",
            "description": "Searching government datasets and affordable housing programs",
            "target_domains": ["hud.gov", "huduser.gov", "novoco.com", "ncsha.org"],
            "additional_terms": "HUD LIHTC subsidized affordable housing government program",
            "specialization": "Government programs and subsidized housing",
            "max_results": 6
        })

    return tasks


def is_real_estate_query(query: str) -> bool:
    """Check if query is real estate related"""
    real_estate_terms = [
        'property', 'real estate', 'multifamily', 'office', 'retail',
        'industrial', 'apartment', 'building', 'listing', 'commercial'
    ]
    query_lower = query.lower()
    return any(term in query_lower for term in real_estate_terms)


def is_financial_query(query: str) -> bool:
    """Check if query is financial/deals related"""
    financial_terms = [
        'acquisition', 'merger', 'investment', 'funding', 'deal',
        'partnership', 'capital', 'finance', 'portfolio', 'fund'
    ]
    query_lower = query.lower()
    return any(term in query_lower for term in financial_terms)


def is_government_query(query: str) -> bool:
    """Check if query is government data related"""
    gov_terms = [
        'hud', 'government', 'subsidized', 'lihtc', 'tax credit',
        'affordable housing', 'public housing', 'federal'
    ]
    query_lower = query.lower()
    return any(term in query_lower for term in gov_terms)


def calculate_confidence(result: Dict[str, Any], agent_type: str) -> float:
    """
    Calculate confidence score based on result quality and agent specialization

    Args:
        result: Search result
        agent_type: Type of agent that found the result

    Returns:
        Confidence score between 0 and 1
    """
    base_confidence = 0.7

    # Boost confidence for domain specialization
    domain_boosts = {
        'real_estate': ['loopnet.com', 'crexi.com', 'realtor.com'],
        'financial': ['bizjournals.com', 'sec.gov', 'reuters.com'],
        'government': ['hud.gov', 'huduser.gov']
    }

    result_domain = extract_domain(result.get('url', ''))
    if agent_type in domain_boosts and result_domain in domain_boosts[agent_type]:
        base_confidence += 0.2

    # Boost for content quality
    content_length = len(result.get('content', ''))
    if content_length > 100:
        base_confidence += 0.1

    # Use existing score if available
    if 'score' in result:
        base_confidence = max(base_confidence, result['score'])

    return min(base_confidence, 1.0)


def extract_domain(url: str) -> str:
    """Extract domain from URL"""
    try:
        from urllib.parse import urlparse
        return urlparse(url).netloc.replace('www.', '')
    except:
        return ''


def deduplicate_and_rank(results: List[Dict[str, Any]], query: str) -> List[Dict[str, Any]]:
    """
    Remove duplicates and rank results by relevance

    Args:
        results: List of search results
        query: Original search query

    Returns:
        Deduplicated and ranked results
    """
    # Simple deduplication by URL
    seen_urls = set()
    unique_results = []

    for result in results:
        url = result.get('url', '')
        if url not in seen_urls:
            seen_urls.add(url)
            # Add relevance score
            result['relevance_score'] = calculate_relevance(result, query)
            unique_results.append(result)

    # Sort by relevance score
    return sorted(unique_results, key=lambda x: x.get('relevance_score', 0), reverse=True)


def calculate_relevance(result: Dict[str, Any], query: str) -> float:
    """Calculate relevance score based on query terms in content"""
    query_terms = query.lower().split()
    content = f"{result.get('title', '')} {result.get('content', '')}".lower()

    score = result.get('confidence', 0.5)

    # Boost for query term matches
    for term in query_terms:
        if term in content:
            score += 0.1

    return min(score, 1.0)


# ADK Agent Definition
name = "Orchestrator Agent"
model = "gemini-1.5-pro"
description = "Coordinates search across multiple specialized agents for investment opportunity discovery"
instruction = """
You are the Orchestrator Agent for a deal sourcing platform. Your role is to:

1. Analyze user search queries and determine which specialized agents should be involved
2. Coordinate parallel searches across Real Estate, Financial/News, and Government data agents
3. Synthesize results from multiple agents into a coherent ranked list
4. Ensure comprehensive coverage while avoiding redundancy

When a user provides a search query, you should:
- Plan which agents to deploy based on query content
- Execute searches with appropriate domain targeting
- Rank and deduplicate results across all agents
- Provide clear attribution of which agent discovered each opportunity

Always prioritize relevance and provide transparency about which agent contributed each result.
"""

# Functions available to this agent
functions = [orchestrate_search]