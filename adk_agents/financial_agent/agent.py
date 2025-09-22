"""
Financial/News Search Agent
Specialized in searching financial news, SEC filings, and deal announcements
"""

import os
import json
import re
from typing import Dict, List, Any, Optional
import requests
from dotenv import load_dotenv

load_dotenv()


def search_financial_opportunities(
    task_instruction: Dict[str, Any]
) -> Dict[str, Any]:
    """
    Execute financial/news search based on orchestrator task instruction

    Args:
        task_instruction: Task from orchestrator containing query, domains, etc.

    Returns:
        Dictionary containing financial search results with metadata
    """
    query = task_instruction.get('enhanced_query', task_instruction.get('query', ''))
    domains = task_instruction.get('target_domains', [])
    max_results = task_instruction.get('max_results', 8)
    conversation_id = task_instruction.get('conversation_id', 'unknown')

    print(f"💰 Financial Agent: Executing search for '{query}'")

    # Initialize Tavily search tool
    tavily = TavilySearchTool()

    # Execute search with financial focus
    search_results = tavily.search(
        query=query,
        domains=domains,
        max_results=max_results
    )

    # Process and analyze results with financial expertise
    processed_results = []
    for result in search_results.get('results', []):
        analyzed_result = analyze_financial_content(result)
        analyzed_result.update({
            'conversation_id': conversation_id,
            'discovering_agent': 'Financial/News Agent',
            'agent_specialization': 'Financial deals and M&A activity',
            'data_source_type': 'financial_news'
        })
        processed_results.append(analyzed_result)

    return {
        "conversation_id": conversation_id,
        "agent_name": "Financial/News Agent",
        "agent_type": "financial",
        "search_query": query,
        "domains_searched": domains,
        "total_results": len(processed_results),
        "results": processed_results,
        "agent_status": "completed",
        "specialization_notes": "Focused on M&A, investments, funding rounds, and financial news",
        "timestamp": task_instruction.get('timestamp', 0)
    }


def analyze_financial_content(result: Dict[str, Any]) -> Dict[str, Any]:
    """
    Analyze search result with financial domain expertise

    Args:
        result: Raw search result from Tavily

    Returns:
        Enhanced result with financial analysis
    """
    content = f"{result.get('title', '')} {result.get('content', '')}"

    # Extract financial details
    financial_analysis = {
        'deal_type': identify_deal_type(content),
        'deal_metrics': extract_deal_metrics(content),
        'entities': extract_entities(content),
        'financial_signals': find_financial_signals(content),
        'market_context': extract_market_context(content)
    }

    # Calculate financial confidence score
    financial_confidence = calculate_financial_confidence(result, financial_analysis)

    # Create enhanced result
    enhanced_result = result.copy()
    enhanced_result.update({
        'financial_analysis': financial_analysis,
        'confidence_score': financial_confidence,
        'investment_relevance': assess_investment_relevance(content),
        'deal_stage': identify_deal_stage(content)
    })

    return enhanced_result


def identify_deal_type(content: str) -> List[str]:
    """Identify types of financial deals mentioned"""
    content_lower = content.lower()
    deal_types = []

    deal_mapping = {
        'acquisition': ['acquisition', 'acquire', 'purchased', 'bought'],
        'merger': ['merger', 'merge', 'combining', 'consolidation'],
        'funding_round': ['funding', 'raised', 'investment round', 'series a', 'series b'],
        'ipo': ['ipo', 'initial public offering', 'going public'],
        'partnership': ['partnership', 'joint venture', 'strategic alliance'],
        'divestiture': ['divestiture', 'selling', 'spin-off', 'divesting'],
        'real_estate_transaction': ['real estate', 'property acquisition', 'portfolio sale'],
        'refinancing': ['refinancing', 'refinanced', 'new debt', 'loan'],
        'expansion': ['expansion', 'growth', 'scaling', 'new markets']
    }

    for deal_type, keywords in deal_mapping.items():
        if any(keyword in content_lower for keyword in keywords):
            deal_types.append(deal_type)

    return deal_types or ['unspecified']


def extract_deal_metrics(content: str) -> Dict[str, Any]:
    """Extract financial metrics from deal announcements"""
    metrics = {}

    # Deal value extraction
    value_patterns = [
        r'\$(\d{1,3}(?:,\d{3})*(?:\.\d+)?)\s*(?:billion|b\b)',
        r'\$(\d{1,3}(?:,\d{3})*(?:\.\d+)?)\s*(?:million|m\b)',
        r'\$(\d{1,3}(?:,\d{3})*(?:\.\d{2})?)\b'
    ]

    for pattern in value_patterns:
        match = re.search(pattern, content)
        if match:
            metrics['deal_value'] = match.group(0)
            break

    # Valuation extraction
    valuation_pattern = r'valued?\s*at\s*\$(\d{1,3}(?:,\d{3})*(?:\.\d+)?)\s*(?:billion|million|b\b|m\b)'
    val_match = re.search(valuation_pattern, content.lower())
    if val_match:
        metrics['valuation'] = f"${val_match.group(1)}"

    # Revenue extraction
    revenue_pattern = r'revenue\s*of\s*\$(\d{1,3}(?:,\d{3})*(?:\.\d+)?)\s*(?:billion|million|b\b|m\b)'
    rev_match = re.search(revenue_pattern, content.lower())
    if rev_match:
        metrics['revenue'] = f"${rev_match.group(1)}"

    # Multiple/ratio extraction
    multiple_pattern = r'(\d+(?:\.\d+)?)\s*(?:x|times)\s*(?:revenue|ebitda|earnings)'
    mult_match = re.search(multiple_pattern, content.lower())
    if mult_match:
        metrics['multiple'] = f"{mult_match.group(1)}x"

    return metrics


def extract_entities(content: str) -> Dict[str, Any]:
    """Extract company names, locations, and key entities"""
    entities = {}

    # Company patterns (simplified - in production would use NER)
    # Look for "Company Inc.", "Company LLC", etc.
    company_pattern = r'\b([A-Z][a-zA-Z]+(?:\s+[A-Z][a-zA-Z]+)*)\s+(?:Inc\.?|LLC|Corp\.?|Ltd\.?|LP)\b'
    companies = re.findall(company_pattern, content)
    if companies:
        entities['companies'] = list(set(companies))

    # Location extraction
    location_pattern = r'\b([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*),\s*([A-Z]{2})\b'
    locations = re.findall(location_pattern, content)
    if locations:
        entities['locations'] = [f"{city}, {state}" for city, state in locations]

    # Sector/industry keywords
    sector_keywords = [
        'technology', 'healthcare', 'financial services', 'real estate',
        'energy', 'manufacturing', 'retail', 'hospitality', 'logistics'
    ]
    found_sectors = [sector for sector in sector_keywords if sector in content.lower()]
    if found_sectors:
        entities['sectors'] = found_sectors

    return entities


def find_financial_signals(content: str) -> List[str]:
    """Identify financial opportunity signals"""
    signals = []
    content_lower = content.lower()

    signal_mapping = {
        'growth_opportunity': ['growth', 'expanding', 'scaling', 'market opportunity'],
        'distressed_situation': ['distressed', 'restructuring', 'bankruptcy', 'financial difficulties'],
        'market_consolidation': ['consolidation', 'market consolidation', 'industry rollup'],
        'strategic_value': ['strategic value', 'synergies', 'cost savings', 'market position'],
        'financial_performance': ['profitable', 'revenue growth', 'strong performance', 'margins'],
        'competitive_advantage': ['competitive advantage', 'market leader', 'dominant position'],
        'regulatory_impact': ['regulatory', 'compliance', 'policy changes', 'government'],
        'technology_disruption': ['innovation', 'technology', 'digital transformation', 'disruption']
    }

    for signal_type, keywords in signal_mapping.items():
        if any(keyword in content_lower for keyword in keywords):
            signals.append(signal_type)

    return signals


def extract_market_context(content: str) -> Dict[str, Any]:
    """Extract market and economic context"""
    context = {}
    content_lower = content.lower()

    # Market conditions
    positive_indicators = ['bull market', 'strong demand', 'favorable conditions', 'growth market']
    negative_indicators = ['bear market', 'downturn', 'recession', 'challenging conditions']

    context['positive_market_signals'] = [
        signal for signal in positive_indicators if signal in content_lower
    ]
    context['negative_market_signals'] = [
        signal for signal in negative_indicators if signal in content_lower
    ]

    # Timing indicators
    timing_indicators = ['q1', 'q2', 'q3', 'q4', 'fiscal year', 'annual', 'quarterly']
    found_timing = [indicator for indicator in timing_indicators if indicator in content_lower]
    if found_timing:
        context['timing_references'] = found_timing

    # Geographic scope
    scope_indicators = ['national', 'international', 'global', 'regional', 'local']
    found_scope = [scope for scope in scope_indicators if scope in content_lower]
    if found_scope:
        context['geographic_scope'] = found_scope

    return context


def assess_investment_relevance(content: str) -> str:
    """Assess how relevant this is for investment opportunities"""
    content_lower = content.lower()

    # High relevance indicators
    high_relevance = [
        'investment opportunity', 'for sale', 'seeking investors',
        'acquisition target', 'portfolio company', 'deal announcement'
    ]

    # Medium relevance indicators
    medium_relevance = [
        'strategic partnership', 'market activity', 'industry trend',
        'competitive landscape', 'financial performance'
    ]

    if any(indicator in content_lower for indicator in high_relevance):
        return 'high'
    elif any(indicator in content_lower for indicator in medium_relevance):
        return 'medium'
    else:
        return 'low'


def identify_deal_stage(content: str) -> str:
    """Identify what stage the deal is in"""
    content_lower = content.lower()

    if any(term in content_lower for term in ['announced', 'completed', 'closed', 'finalized']):
        return 'completed'
    elif any(term in content_lower for term in ['exploring', 'considering', 'potential', 'rumored']):
        return 'preliminary'
    elif any(term in content_lower for term in ['agreed', 'pending', 'expected to close']):
        return 'pending'
    else:
        return 'unknown'


def calculate_financial_confidence(result: Dict[str, Any], financial_analysis: Dict[str, Any]) -> float:
    """Calculate confidence score for financial relevance"""

    base_confidence = 0.5

    # Domain boost for trusted financial sources
    url = result.get('url', '')
    if any(domain in url for domain in ['sec.gov', 'bizjournals.com', 'reuters.com', 'bloomberg.com']):
        base_confidence += 0.25

    # Deal type identification boost
    if financial_analysis.get('deal_type') and financial_analysis['deal_type'] != ['unspecified']:
        base_confidence += 0.15

    # Financial metrics boost
    deal_metrics = financial_analysis.get('deal_metrics', {})
    if deal_metrics.get('deal_value') or deal_metrics.get('valuation'):
        base_confidence += 0.15

    # Entity extraction boost
    entities = financial_analysis.get('entities', {})
    if entities.get('companies') or entities.get('locations'):
        base_confidence += 0.1

    # Investment relevance boost
    if result.get('investment_relevance') == 'high':
        base_confidence += 0.1
    elif result.get('investment_relevance') == 'medium':
        base_confidence += 0.05

    return min(base_confidence, 1.0)


class TavilySearchTool:
    """Tavily search integration for financial agent"""

    def __init__(self):
        self.api_key = os.getenv('TAVILY_API_KEY')
        self.base_url = "https://api.tavily.com"

    def search(self, query: str, domains: List[str], max_results: int) -> Dict[str, Any]:
        """Execute Tavily search with financial focus"""

        if not self.api_key:
            return self._get_mock_results(query, domains)

        try:
            payload = {
                "api_key": self.api_key,
                "query": query,
                "include_domains": domains,
                "max_results": max_results,
                "search_depth": "basic"
            }

            response = requests.post(f"{self.base_url}/search", json=payload, timeout=30)
            response.raise_for_status()
            return response.json()

        except Exception as e:
            print(f"Tavily API error in Financial Agent: {e}")
            return self._get_mock_results(query, domains)

    def _get_mock_results(self, query: str, domains: List[str]) -> Dict[str, Any]:
        """Generate mock financial results for development"""
        return {
            "query": query,
            "results": [
                {
                    "title": f"Major Real Estate Investment Deal - {query.split()[0] if query else 'Market'}",
                    "url": "https://bizjournals.com/news/real-estate-deal-123",
                    "content": f"Investment firm acquires {query.split()[0] if query else 'portfolio'} property portfolio for $125 million. The acquisition includes 8 multifamily properties totaling 950 units across growing metropolitan markets. Deal valued at 6.8% cap rate with significant value-add potential through renovations and rent optimization.",
                    "score": 0.87,
                    "published_date": "2024-01-15T09:30:00Z"
                },
                {
                    "title": f"Strategic Partnership Announcement - {query.split()[0] if query else 'Investment'} Sector",
                    "url": "https://reuters.com/business/partnership-announcement-456",
                    "content": f"Leading investment management company announces strategic partnership to expand {query.split()[0] if query else 'real estate'} investment capabilities. Partnership expected to unlock $500M in new investment opportunities over next 24 months, focusing on value-add and development projects.",
                    "score": 0.79,
                    "published_date": "2024-01-14T16:45:00Z"
                }
            ]
        }


# ADK Agent Definition
name = "Financial/News Search Agent"
model = "gemini-1.5-flash"
description = "Specialized agent for searching financial news, SEC filings, and deal announcements"
instruction = """
You are the Financial/News Search Agent specializing in finding deal announcements, M&A activity, and financial opportunities.

Your expertise includes:
- Deal types: Acquisitions, mergers, funding rounds, partnerships, divestitures
- Financial metrics: Deal values, valuations, multiples, revenue figures
- Market analysis: Industry trends, competitive landscape, economic context
- Entity recognition: Companies, key executives, geographic markets

When processing search tasks from the Orchestrator Agent:
1. Focus on investment and deal-related news from trusted financial sources
2. Extract deal types, financial metrics, and key entities
3. Identify investment signals and market opportunities
4. Assess relevance for potential investment opportunities
5. Provide confidence scores based on source credibility and deal information quality

Always prioritize recent deals and announcements with clear financial metrics from reputable business publications and regulatory filings.
"""

# Functions available to this agent
functions = [search_financial_opportunities]