"""
Government Data Search Agent
Specialized in searching government datasets, HUD programs, and affordable housing opportunities
"""

import os
import json
import re
from typing import Dict, List, Any, Optional
import requests
from dotenv import load_dotenv

load_dotenv()


def search_government_opportunities(
    task_instruction: Dict[str, Any]
) -> Dict[str, Any]:
    """
    Execute government data search based on orchestrator task instruction

    Args:
        task_instruction: Task from orchestrator containing query, domains, etc.

    Returns:
        Dictionary containing government search results with metadata
    """
    query = task_instruction.get('enhanced_query', task_instruction.get('query', ''))
    domains = task_instruction.get('target_domains', [])
    max_results = task_instruction.get('max_results', 6)
    conversation_id = task_instruction.get('conversation_id', 'unknown')

    print(f"🏛️ Government Agent: Executing search for '{query}'")

    # Initialize Tavily search tool
    tavily = TavilySearchTool()

    # Execute search with government data focus
    search_results = tavily.search(
        query=query,
        domains=domains,
        max_results=max_results
    )

    # Process and analyze results with government data expertise
    processed_results = []
    for result in search_results.get('results', []):
        analyzed_result = analyze_government_content(result)
        analyzed_result.update({
            'conversation_id': conversation_id,
            'discovering_agent': 'Government Data Agent',
            'agent_specialization': 'Government programs and subsidized housing',
            'data_source_type': 'government_data'
        })
        processed_results.append(analyzed_result)

    return {
        "conversation_id": conversation_id,
        "agent_name": "Government Data Agent",
        "agent_type": "government",
        "search_query": query,
        "domains_searched": domains,
        "total_results": len(processed_results),
        "results": processed_results,
        "agent_status": "completed",
        "specialization_notes": "Focused on HUD programs, LIHTC properties, and affordable housing opportunities",
        "timestamp": task_instruction.get('timestamp', 0)
    }


def analyze_government_content(result: Dict[str, Any]) -> Dict[str, Any]:
    """
    Analyze search result with government data domain expertise

    Args:
        result: Raw search result from Tavily

    Returns:
        Enhanced result with government data analysis
    """
    content = f"{result.get('title', '')} {result.get('content', '')}"

    # Extract government program details
    government_analysis = {
        'program_types': identify_government_programs(content),
        'funding_info': extract_funding_information(content),
        'eligibility_criteria': extract_eligibility_info(content),
        'geographic_scope': extract_geographic_scope(content),
        'compliance_requirements': find_compliance_indicators(content)
    }

    # Calculate government data confidence score
    gov_confidence = calculate_government_confidence(result, government_analysis)

    # Create enhanced result
    enhanced_result = result.copy()
    enhanced_result.update({
        'government_analysis': government_analysis,
        'confidence_score': gov_confidence,
        'program_relevance': assess_program_relevance(content),
        'investment_angle': identify_investment_opportunities(content)
    })

    return enhanced_result


def identify_government_programs(content: str) -> List[str]:
    """Identify types of government programs mentioned"""
    content_lower = content.lower()
    programs = []

    program_mapping = {
        'lihtc': ['lihtc', 'low income housing tax credit', 'tax credit', '9% credit', '4% credit'],
        'hud_programs': ['hud', 'housing and urban development', 'section 8', 'project based vouchers'],
        'usda_rural': ['usda rural development', 'rural housing', 'usda programs'],
        'cdbg': ['cdbg', 'community development block grant', 'block grant'],
        'home_program': ['home investment partnerships', 'home program', 'home funds'],
        'new_markets_tax_credit': ['new markets tax credit', 'nmtc', 'new markets'],
        'opportunity_zones': ['opportunity zones', 'qualified opportunity fund', 'qof'],
        'public_housing': ['public housing', 'housing authority', 'pha'],
        'affordable_housing_trust': ['housing trust fund', 'affordable housing trust'],
        'historic_tax_credit': ['historic tax credit', 'historic preservation', 'rehabilitation credit']
    }

    for program_type, keywords in program_mapping.items():
        if any(keyword in content_lower for keyword in keywords):
            programs.append(program_type)

    return programs or ['unspecified']


def extract_funding_information(content: str) -> Dict[str, Any]:
    """Extract funding amounts and financial details"""
    funding_info = {}

    # Grant/funding amounts
    funding_patterns = [
        r'\$(\d{1,3}(?:,\d{3})*(?:\.\d+)?)\s*(?:million|m\b)',
        r'\$(\d{1,3}(?:,\d{3})*(?:\.\d{2})?)\b'
    ]

    for pattern in funding_patterns:
        match = re.search(pattern, content)
        if match:
            funding_info['funding_amount'] = match.group(0)
            break

    # Tax credit amounts
    credit_pattern = r'\$(\d{1,3}(?:,\d{3})*)\s*(?:in\s*)?(?:tax\s*)?credits?'
    credit_match = re.search(credit_pattern, content.lower())
    if credit_match:
        funding_info['tax_credits'] = f"${credit_match.group(1)} in tax credits"

    # Interest rates (for government loans)
    rate_pattern = r'(\d+(?:\.\d+)?)\s*%\s*(?:interest|rate)'
    rate_match = re.search(rate_pattern, content.lower())
    if rate_match:
        funding_info['interest_rate'] = f"{rate_match.group(1)}%"

    # Loan terms
    term_pattern = r'(\d+)\s*year\s*(?:loan|term)'
    term_match = re.search(term_pattern, content.lower())
    if term_match:
        funding_info['loan_term'] = f"{term_match.group(1)} years"

    return funding_info


def extract_eligibility_info(content: str) -> List[str]:
    """Extract eligibility criteria and requirements"""
    eligibility = []
    content_lower = content.lower()

    criteria_mapping = {
        'income_limits': ['income limits', 'area median income', 'ami', 'low income'],
        'geographic_requirements': ['rural area', 'urban area', 'qualified census tract', 'difficult development area'],
        'use_restrictions': ['affordable housing', 'rent restrictions', 'income restricted'],
        'compliance_period': ['15 year compliance', '30 year', 'extended use'],
        'developer_requirements': ['qualified developer', 'experienced developer', 'nonprofit'],
        'tenant_requirements': ['low income tenants', 'moderate income', 'workforce housing']
    }

    for criteria_type, keywords in criteria_mapping.items():
        if any(keyword in content_lower for keyword in keywords):
            eligibility.append(criteria_type)

    return eligibility


def extract_geographic_scope(content: str) -> Dict[str, Any]:
    """Extract geographic information and scope"""
    geographic_info = {}

    # State/local identification
    state_pattern = r'\b([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*),\s*([A-Z]{2})\b'
    state_matches = re.findall(state_pattern, content)
    if state_matches:
        geographic_info['specific_locations'] = [f"{city}, {state}" for city, state in state_matches]

    # State-only pattern
    state_only_pattern = r'\b([A-Z]{2})\s+(?:state|government|housing)\b'
    state_only_matches = re.findall(state_only_pattern, content)
    if state_only_matches:
        geographic_info['states'] = list(set(state_only_matches))

    # National vs local scope
    content_lower = content.lower()
    if 'national' in content_lower or 'federal' in content_lower:
        geographic_info['scope'] = 'national'
    elif 'state' in content_lower:
        geographic_info['scope'] = 'state'
    elif 'local' in content_lower or 'county' in content_lower:
        geographic_info['scope'] = 'local'

    return geographic_info


def find_compliance_indicators(content: str) -> List[str]:
    """Identify compliance and regulatory requirements"""
    compliance = []
    content_lower = content.lower()

    compliance_mapping = {
        'environmental_review': ['environmental review', 'nepa', 'environmental assessment'],
        'prevailing_wage': ['prevailing wage', 'davis bacon', 'labor standards'],
        'minority_participation': ['mbe', 'wbe', 'minority business enterprise', 'section 3'],
        'affirmative_marketing': ['affirmative marketing', 'fair housing', 'equal opportunity'],
        'asset_management': ['asset management', 'long term monitoring', 'compliance monitoring'],
        'reporting_requirements': ['annual reporting', 'compliance certification', 'monitoring']
    }

    for compliance_type, keywords in compliance_mapping.items():
        if any(keyword in content_lower for keyword in keywords):
            compliance.append(compliance_type)

    return compliance


def assess_program_relevance(content: str) -> str:
    """Assess relevance for investment opportunities"""
    content_lower = content.lower()

    # High relevance indicators
    high_relevance = [
        'investment opportunity', 'developer opportunity', 'funding available',
        'tax credit allocation', 'new program', 'application deadline'
    ]

    # Medium relevance indicators
    medium_relevance = [
        'program guidelines', 'policy update', 'funding announcement',
        'application process', 'program availability'
    ]

    if any(indicator in content_lower for indicator in high_relevance):
        return 'high'
    elif any(indicator in content_lower for indicator in medium_relevance):
        return 'medium'
    else:
        return 'low'


def identify_investment_opportunities(content: str) -> Dict[str, Any]:
    """Identify how government programs create investment opportunities"""
    opportunities = {}
    content_lower = content.lower()

    # Tax credit opportunities
    if any(term in content_lower for term in ['tax credit', 'credit allocation', 'equity']):
        opportunities['tax_credit_equity'] = True

    # Loan opportunities
    if any(term in content_lower for term in ['loan', 'financing', 'below market rate']):
        opportunities['subsidized_financing'] = True

    # Development opportunities
    if any(term in content_lower for term in ['development', 'construction', 'rehabilitation']):
        opportunities['development_opportunity'] = True

    # Partnership opportunities
    if any(term in content_lower for term in ['partnership', 'joint venture', 'nonprofit']):
        opportunities['partnership_potential'] = True

    # Investment vehicle opportunities
    if any(term in content_lower for term in ['fund', 'syndication', 'investor']):
        opportunities['investment_vehicle'] = True

    return opportunities


def calculate_government_confidence(result: Dict[str, Any], government_analysis: Dict[str, Any]) -> float:
    """Calculate confidence score for government data relevance"""

    base_confidence = 0.5

    # Domain boost for government sources
    url = result.get('url', '')
    gov_domains = ['hud.gov', 'huduser.gov', 'usda.gov', 'treasury.gov', 'irs.gov']
    if any(domain in url for domain in gov_domains):
        base_confidence += 0.3
    elif any(domain in url for domain in ['novoco.com', 'ncsha.org']):
        base_confidence += 0.2  # Trusted industry sources

    # Program identification boost
    programs = government_analysis.get('program_types', [])
    if programs and programs != ['unspecified']:
        base_confidence += 0.15

    # Funding information boost
    funding_info = government_analysis.get('funding_info', {})
    if funding_info.get('funding_amount') or funding_info.get('tax_credits'):
        base_confidence += 0.15

    # Geographic scope boost
    geographic_scope = government_analysis.get('geographic_scope', {})
    if geographic_scope.get('specific_locations') or geographic_scope.get('states'):
        base_confidence += 0.1

    # Investment relevance boost
    if result.get('program_relevance') == 'high':
        base_confidence += 0.1

    return min(base_confidence, 1.0)


class TavilySearchTool:
    """Tavily search integration for government data agent"""

    def __init__(self):
        self.api_key = os.getenv('TAVILY_API_KEY')
        self.base_url = "https://api.tavily.com"

    def search(self, query: str, domains: List[str], max_results: int) -> Dict[str, Any]:
        """Execute Tavily search with government data focus"""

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
            print(f"Tavily API error in Government Agent: {e}")
            return self._get_mock_results(query, domains)

    def _get_mock_results(self, query: str, domains: List[str]) -> Dict[str, Any]:
        """Generate mock government data results for development"""
        return {
            "query": query,
            "results": [
                {
                    "title": f"LIHTC Allocation Available - {query.split()[0] if query else 'State'} Housing Authority",
                    "url": "https://huduser.gov/portal/datasets/lihtc-allocation-2024",
                    "content": f"State housing authority announces $45 million in Low Income Housing Tax Credits (LIHTC) available for {query.split()[0] if query else 'affordable housing'} development. 9% competitive credits available for new construction and substantial rehabilitation projects. Application deadline March 15, 2024. Projects must serve tenants at 60% AMI or below.",
                    "score": 0.91,
                    "published_date": "2024-01-10T14:00:00Z"
                },
                {
                    "title": f"HUD Choice Neighborhoods Grant - {query.split()[0] if query else 'Urban'} Redevelopment",
                    "url": "https://hud.gov/program_offices/public_indian_housing/programs/ph/cn",
                    "content": f"HUD announces $35 million Choice Neighborhoods implementation grant for {query.split()[0] if query else 'downtown'} redevelopment. Grant supports transformation of distressed public housing and surrounding neighborhood. Requires private investment partnerships and mixed-income development approach.",
                    "score": 0.84,
                    "published_date": "2024-01-12T11:30:00Z"
                }
            ]
        }


# ADK Agent Definition
name = "Government Data Search Agent"
model = "gemini-1.5-flash"
description = "Specialized agent for searching government datasets, HUD programs, and affordable housing opportunities"
instruction = """
You are the Government Data Search Agent specializing in finding government programs, funding opportunities, and regulatory information related to affordable housing and community development.

Your expertise includes:
- Housing programs: LIHTC, HUD Section 8, USDA Rural Development, Public Housing
- Tax credits: Low Income Housing Tax Credits, New Markets Tax Credits, Historic Tax Credits
- Grant programs: CDBG, HOME, Choice Neighborhoods, Housing Trust Funds
- Regulatory compliance: Fair Housing, Environmental Review, Prevailing Wage requirements

When processing search tasks from the Orchestrator Agent:
1. Focus on government funding programs and affordable housing initiatives
2. Extract program types, funding amounts, and eligibility criteria
3. Identify compliance requirements and application deadlines
4. Assess investment opportunities created by government programs
5. Provide confidence scores based on source authority and program relevance

Always prioritize official government sources and established industry organizations for accurate program information.
"""

# Functions available to this agent
functions = [search_government_opportunities]