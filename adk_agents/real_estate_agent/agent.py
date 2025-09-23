"""
Real Estate Search Agent
Specialized in searching property listings and real estate platforms
"""

import os
import json
import re
import asyncio
from typing import Dict, List, Any, Optional
import requests
from dotenv import load_dotenv
import sys

# Add backend to path for service imports
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..', 'backend'))
from app.services.tavily_service import tavily_service

load_dotenv()


async def search_real_estate_opportunities(
    task_instruction: Dict[str, Any]
) -> Dict[str, Any]:
    """
    Execute real estate search based on orchestrator task instruction

    Args:
        task_instruction: Task from orchestrator containing query, domains, etc.

    Returns:
        Dictionary containing real estate search results with metadata
    """
    query = task_instruction.get('enhanced_query', task_instruction.get('query', ''))
    domains = task_instruction.get('target_domains', [])
    max_results = task_instruction.get('max_results', 8)
    conversation_id = task_instruction.get('conversation_id', 'unknown')

    print(f"🏢 Real Estate Agent: Executing search for '{query}'")

    # Real estate specific domains for focused searches
    real_estate_domains = domains or [
        'loopnet.com',
        'crexi.com',
        'realtor.com',
        'commercial.realtor.com',
        'reonomy.com',
        'brevitas.com'
    ]

    # Execute search with real estate focus using centralized service
    search_results = await tavily_service.search(
        query=query,
        max_results=max_results,
        include_domains=real_estate_domains,
        search_depth="basic"
    )

    # Process and analyze results with real estate expertise
    processed_results = []
    for result in search_results.get('results', []):
        analyzed_result = analyze_real_estate_content(result)
        analyzed_result.update({
            'conversation_id': conversation_id,
            'discovering_agent': 'Real Estate Agent',
            'agent_specialization': 'Commercial real estate and investment properties',
            'data_source_type': 'real_estate_listing'
        })
        processed_results.append(analyzed_result)

    return {
        "conversation_id": conversation_id,
        "agent_name": "Real Estate Agent",
        "agent_type": "real_estate",
        "search_query": query,
        "domains_searched": domains,
        "total_results": len(processed_results),
        "results": processed_results,
        "agent_status": "completed",
        "specialization_notes": "Focused on commercial properties, cap rates, and investment metrics",
        "timestamp": task_instruction.get('timestamp', 0)
    }


def analyze_real_estate_content(result: Dict[str, Any]) -> Dict[str, Any]:
    """
    Analyze search result with real estate domain expertise

    Args:
        result: Raw search result from Tavily

    Returns:
        Enhanced result with real estate analysis
    """
    content = f"{result.get('title', '')} {result.get('content', '')}"

    # Extract property details
    property_analysis = {
        'property_type': extract_property_type(content),
        'financial_metrics': extract_financial_metrics(content),
        'location_info': extract_location_details(content),
        'investment_indicators': find_investment_signals(content),
        'property_details': extract_physical_details(content)
    }

    # Calculate real estate confidence score
    re_confidence = calculate_re_confidence(result, property_analysis)

    # Create enhanced result
    enhanced_result = result.copy()
    enhanced_result.update({
        'real_estate_analysis': property_analysis,
        'confidence_score': re_confidence,
        'relevance_factors': identify_relevance_factors(content),
        'investment_grade': classify_investment_grade(property_analysis)
    })

    return enhanced_result


def extract_property_type(content: str) -> List[str]:
    """Extract property types from content"""
    content_lower = content.lower()

    property_types = []
    type_mapping = {
        'multifamily': ['multifamily', 'apartment', 'residential rental', 'units'],
        'office': ['office', 'corporate', 'headquarters', 'commercial office'],
        'retail': ['retail', 'shopping', 'store', 'restaurant', 'commercial retail'],
        'industrial': ['industrial', 'warehouse', 'manufacturing', 'distribution'],
        'mixed_use': ['mixed-use', 'mixed use', 'multi-use'],
        'hospitality': ['hotel', 'motel', 'hospitality', 'lodging'],
        'healthcare': ['medical', 'healthcare', 'hospital', 'clinic']
    }

    for prop_type, keywords in type_mapping.items():
        if any(keyword in content_lower for keyword in keywords):
            property_types.append(prop_type)

    return property_types or ['unspecified']


def extract_financial_metrics(content: str) -> Dict[str, Any]:
    """Extract financial metrics like cap rates, prices, NOI"""
    metrics = {}

    # Cap rate extraction
    cap_rate_patterns = [
        r'(\d+(?:\.\d+)?)\s*%?\s*cap\s*rate',
        r'cap\s*rate\s*of\s*(\d+(?:\.\d+)?)\s*%'
    ]
    for pattern in cap_rate_patterns:
        match = re.search(pattern, content.lower())
        if match:
            metrics['cap_rate'] = f"{match.group(1)}%"
            break

    # Price extraction
    price_patterns = [
        r'\$(\d{1,3}(?:,\d{3})*(?:\.\d{2})?)\s*(?:million|m\b)',
        r'\$(\d{1,3}(?:,\d{3})*(?:\.\d{2})?)\b'
    ]
    for pattern in price_patterns:
        match = re.search(pattern, content)
        if match:
            metrics['asking_price'] = match.group(0)
            break

    # NOI extraction
    noi_pattern = r'\$(\d{1,3}(?:,\d{3})*)\s*(?:noi|net\s*operating\s*income)'
    noi_match = re.search(noi_pattern, content.lower())
    if noi_match:
        metrics['noi'] = f"${noi_match.group(1)}"

    # Cash flow indicators
    if 'cash flow' in content.lower():
        metrics['cash_flow_mentioned'] = True

    return metrics


def extract_location_details(content: str) -> Dict[str, Any]:
    """Extract location and geographic information"""
    location_info = {}

    # City, State pattern
    location_pattern = r'\b([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*),\s*([A-Z]{2})\b'
    location_match = re.search(location_pattern, content)
    if location_match:
        location_info['city'] = location_match.group(1)
        location_info['state'] = location_match.group(2)
        location_info['full_location'] = location_match.group(0)

    # Neighborhood/area indicators
    area_keywords = ['downtown', 'suburb', 'metro', 'district', 'neighborhood']
    found_areas = [keyword for keyword in area_keywords if keyword in content.lower()]
    if found_areas:
        location_info['area_descriptors'] = found_areas

    return location_info


def extract_physical_details(content: str) -> Dict[str, Any]:
    """Extract physical property details"""
    details = {}

    # Square footage
    sf_patterns = [
        r'(\d{1,3}(?:,\d{3})*)\s*(?:sq\.?\s*ft\.?|square\s*feet|sf\b)',
    ]
    for pattern in sf_patterns:
        match = re.search(pattern, content.lower())
        if match:
            details['square_footage'] = match.group(1).replace(',', '')
            break

    # Number of units (for multifamily)
    unit_pattern = r'(\d+)\s*(?:units?|doors?)\b'
    unit_match = re.search(unit_pattern, content.lower())
    if unit_match:
        details['units'] = unit_match.group(1)

    # Building age/year built
    year_pattern = r'(?:built|constructed)\s*(?:in\s*)?(\d{4})'
    year_match = re.search(year_pattern, content.lower())
    if year_match:
        details['year_built'] = year_match.group(1)

    return details


def find_investment_signals(content: str) -> List[str]:
    """Identify investment opportunity signals"""
    signals = []
    content_lower = content.lower()

    signal_mapping = {
        'value_add_opportunity': ['value add', 'value-add', 'renovation', 'improvement', 'repositioning'],
        'stable_income': ['stable income', 'consistent cash flow', 'triple net', 'nnn'],
        'growth_potential': ['growth potential', 'appreciation', 'emerging area', 'development'],
        'distressed_sale': ['distressed', 'motivated seller', 'below market', 'quick sale'],
        'financing_available': ['financing available', 'assumable loan', 'seller financing'],
        'high_occupancy': ['high occupancy', 'fully leased', '100% occupied', 'stable tenancy'],
        'prime_location': ['prime location', 'desirable area', 'high traffic', 'downtown']
    }

    for signal_type, keywords in signal_mapping.items():
        if any(keyword in content_lower for keyword in keywords):
            signals.append(signal_type)

    return signals


def identify_relevance_factors(content: str) -> List[str]:
    """Identify factors that make this result relevant for investment"""
    factors = []
    content_lower = content.lower()

    if any(term in content_lower for term in ['for sale', 'acquisition', 'investment']):
        factors.append('available_for_purchase')

    if any(term in content_lower for term in ['cap rate', 'noi', 'cash flow']):
        factors.append('financial_metrics_available')

    if any(term in content_lower for term in ['class a', 'class b', 'institutional']):
        factors.append('institutional_quality')

    if any(term in content_lower for term in ['opportunity', 'investment', 'portfolio']):
        factors.append('investment_focused')

    return factors


def classify_investment_grade(property_analysis: Dict[str, Any]) -> str:
    """Classify the investment grade of the property"""

    # Check for premium indicators
    if (property_analysis.get('financial_metrics', {}).get('cap_rate') and
        'prime_location' in property_analysis.get('investment_indicators', [])):
        return 'Grade_A'

    # Check for value-add indicators
    if 'value_add_opportunity' in property_analysis.get('investment_indicators', []):
        return 'Value_Add'

    # Check for distressed indicators
    if 'distressed_sale' in property_analysis.get('investment_indicators', []):
        return 'Distressed'

    # Check for stable income indicators
    if 'stable_income' in property_analysis.get('investment_indicators', []):
        return 'Core'

    return 'Standard'


def calculate_re_confidence(result: Dict[str, Any], property_analysis: Dict[str, Any]) -> float:
    """Calculate confidence score for real estate relevance"""

    base_confidence = 0.5

    # Domain boost
    url = result.get('url', '')
    if any(domain in url for domain in ['loopnet.com', 'crexi.com', 'realtor.com']):
        base_confidence += 0.25

    # Property type identification boost
    if property_analysis.get('property_type') and property_analysis['property_type'] != ['unspecified']:
        base_confidence += 0.15

    # Financial metrics boost
    financial_metrics = property_analysis.get('financial_metrics', {})
    if financial_metrics.get('cap_rate') or financial_metrics.get('asking_price'):
        base_confidence += 0.15

    # Investment signals boost
    if property_analysis.get('investment_indicators'):
        base_confidence += 0.1

    # Location information boost
    if property_analysis.get('location_info', {}).get('full_location'):
        base_confidence += 0.05

    return min(base_confidence, 1.0)


# Wrapper function for backward compatibility
def search_real_estate_opportunities_sync(task_instruction: Dict[str, Any]) -> Dict[str, Any]:
    """
    Synchronous wrapper for the async search function
    """
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    try:
        return loop.run_until_complete(search_real_estate_opportunities(task_instruction))
    finally:
        loop.close()

# For backward compatibility, keep the sync version as the main export
search_real_estate_opportunities_main = search_real_estate_opportunities_sync


# ADK Agent Definition
name = "Real Estate Search Agent"
model = "gemini-1.5-flash"
description = "Specialized agent for searching commercial real estate listings and investment properties"
instruction = """
You are the Real Estate Search Agent specializing in finding commercial and investment property opportunities.

Your expertise includes:
- Property types: Multifamily, office, retail, industrial, mixed-use
- Investment metrics: Cap rates, NOI, cash flow analysis, price per square foot
- Market analysis: Location assessment, property condition, growth potential
- Deal structures: Financing options, acquisition terms, value-add opportunities

When processing search tasks from the Orchestrator Agent:
1. Focus on investment-grade commercial properties
2. Extract and analyze key financial metrics (cap rates, NOI, asking prices)
3. Identify property types and physical characteristics
4. Assess investment potential and opportunity signals
5. Provide confidence scores based on data quality and investment relevance

Always prioritize properties with clear financial metrics and strong fundamentals for institutional investors.
"""

# Functions available to this agent
functions = [search_real_estate_opportunities_sync]