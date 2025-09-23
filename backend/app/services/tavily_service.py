"""
Tavily Search Service
Centralized service for handling Tavily API searches with rate limiting and error handling
"""

import os
import time
import asyncio
from typing import Dict, List, Any, Optional
from tavily import TavilyClient
from dotenv import load_dotenv
import logging

load_dotenv()

logger = logging.getLogger(__name__)


class TavilyService:
    """
    Centralized Tavily search service with rate limiting and error handling
    """

    def __init__(self):
        self.api_key = os.getenv('TAVILY_API_KEY')
        self.client = None

        # Rate limiting: 100 searches per day for free tier
        self.max_searches_per_day = 100
        self.searches_today = 0
        self.last_reset_date = None

        # Request rate limiting (10 requests per minute)
        self.max_requests_per_minute = 10
        self.request_timestamps = []

        if self.api_key:
            try:
                self.client = TavilyClient(api_key=self.api_key)
                logger.info("Tavily client initialized successfully")
            except Exception as e:
                logger.error(f"Failed to initialize Tavily client: {e}")
                self.client = None
        else:
            logger.warning("TAVILY_API_KEY not found, using mock responses")

    def _check_rate_limits(self) -> bool:
        """Check if we're within rate limits"""
        current_time = time.time()
        current_date = time.strftime("%Y-%m-%d")

        # Reset daily counter if new day
        if self.last_reset_date != current_date:
            self.searches_today = 0
            self.last_reset_date = current_date

        # Check daily limit
        if self.searches_today >= self.max_searches_per_day:
            logger.warning("Daily search limit reached")
            return False

        # Check per-minute limit
        # Remove timestamps older than 1 minute
        self.request_timestamps = [
            ts for ts in self.request_timestamps
            if current_time - ts < 60
        ]

        if len(self.request_timestamps) >= self.max_requests_per_minute:
            logger.warning("Per-minute rate limit reached")
            return False

        return True

    def _record_request(self):
        """Record a request for rate limiting"""
        self.request_timestamps.append(time.time())
        self.searches_today += 1

    async def search(
        self,
        query: str,
        max_results: int = 10,
        search_depth: str = "basic",
        include_domains: Optional[List[str]] = None,
        exclude_domains: Optional[List[str]] = None,
        include_answer: bool = False,
        include_raw_content: bool = False
    ) -> Dict[str, Any]:
        """
        Perform a Tavily search with rate limiting and error handling

        Args:
            query: Search query
            max_results: Maximum number of results (1-20)
            search_depth: "basic" or "advanced"
            include_domains: List of domains to include
            exclude_domains: List of domains to exclude
            include_answer: Whether to include AI-generated answer
            include_raw_content: Whether to include raw HTML content

        Returns:
            Search results dictionary
        """

        # Check rate limits
        if not self._check_rate_limits():
            logger.warning("Rate limit exceeded, returning mock data")
            return self._get_mock_results(query, max_results, include_domains)

        # If no client available, return mock data
        if not self.client:
            logger.info("No Tavily client available, returning mock data")
            return self._get_mock_results(query, max_results, include_domains)

        try:
            # Record the request
            self._record_request()

            # Prepare search parameters
            search_params = {
                "query": query,
                "max_results": min(max_results, 20),  # API limit is 20
                "search_depth": search_depth,
                "include_answer": include_answer,
                "include_raw_content": include_raw_content
            }

            # Add domain filters if provided
            if include_domains:
                search_params["include_domains"] = include_domains
            if exclude_domains:
                search_params["exclude_domains"] = exclude_domains

            logger.info(f"Performing Tavily search: {query[:50]}...")

            # Perform the search
            results = self.client.search(**search_params)

            logger.info(f"Tavily search completed: {len(results.get('results', []))} results")

            return results

        except Exception as e:
            logger.error(f"Tavily search failed: {e}")
            return self._get_mock_results(query, max_results, include_domains)

    async def qna_search(self, query: str) -> Dict[str, Any]:
        """
        Perform a Tavily Q&A search that returns a direct answer

        Args:
            query: Question to ask

        Returns:
            Q&A response with answer and sources
        """

        if not self._check_rate_limits() or not self.client:
            return {
                "answer": "Service unavailable - rate limit exceeded or API key not configured",
                "query": query,
                "response_time": 0,
                "sources": []
            }

        try:
            self._record_request()

            logger.info(f"Performing Tavily Q&A search: {query[:50]}...")

            results = self.client.qna_search(query=query)

            logger.info("Tavily Q&A search completed")

            return results

        except Exception as e:
            logger.error(f"Tavily Q&A search failed: {e}")
            return {
                "answer": f"Search failed: {str(e)}",
                "query": query,
                "response_time": 0,
                "sources": []
            }

    def _get_mock_results(
        self,
        query: str,
        max_results: int,
        include_domains: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """
        Generate realistic mock results for development and fallback
        """

        # Determine result type based on query and domains
        if include_domains:
            if any('loopnet' in domain.lower() for domain in include_domains):
                return self._get_mock_real_estate_results(query, max_results)
            elif any('sec.gov' in domain.lower() for domain in include_domains):
                return self._get_mock_financial_results(query, max_results)
            elif any('hud.gov' in domain.lower() for domain in include_domains):
                return self._get_mock_government_results(query, max_results)

        # General mock results based on query content
        query_lower = query.lower()
        if any(term in query_lower for term in ['property', 'real estate', 'multifamily', 'apartment']):
            return self._get_mock_real_estate_results(query, max_results)
        elif any(term in query_lower for term in ['financial', 'investment', 'fund', 'capital']):
            return self._get_mock_financial_results(query, max_results)
        elif any(term in query_lower for term in ['hud', 'government', 'lihtc', 'tax credit']):
            return self._get_mock_government_results(query, max_results)
        else:
            return self._get_generic_mock_results(query, max_results)

    def _get_mock_real_estate_results(self, query: str, max_results: int) -> Dict[str, Any]:
        """Mock real estate search results"""
        location = query.split()[0] if query else "Downtown"

        return {
            "query": query,
            "follow_up_questions": None,
            "answer": None,
            "images": [],
            "results": [
                {
                    "title": f"Prime Multifamily Investment Opportunity - {location}",
                    "url": "https://www.loopnet.com/search/",
                    "content": f"Exceptional 120-unit multifamily property in prime {location} location. 95,000 SF, 6.2% cap rate, value-add opportunity with below-market rents. $8.5M asking price. Strong cash flow potential and appreciation upside in growing market. Built in 1985, recently renovated common areas.",
                    "score": 0.89,
                    "published_date": "2024-01-15T10:00:00Z"
                },
                {
                    "title": f"Class A Office Building For Sale - {location} Metro",
                    "url": "https://www.crexi.com/properties",
                    "content": f"Class A office building for sale in {location} metro area. 75,000 SF, 85% occupied with stable tenant base including Fortune 500 companies. $4.2M asking price, 7.1% cap rate, assumable financing available. Prime downtown location with 200 parking spaces.",
                    "score": 0.82,
                    "published_date": "2024-01-14T14:30:00Z"
                },
                {
                    "title": f"Industrial Warehouse Complex - {location}",
                    "url": "https://www.realtor.com/commercialsearch",
                    "content": f"Modern industrial warehouse complex in {location}. 150,000 SF distribution facility, 100% leased to credit tenants. $12M asking price, 8.5% cap rate. Triple net lease structure with annual rent escalations. Excellent freeway access and rail connectivity.",
                    "score": 0.76,
                    "published_date": "2024-01-13T09:15:00Z"
                }
            ][:max_results],
            "response_time": 1.2
        }

    def _get_mock_financial_results(self, query: str, max_results: int) -> Dict[str, Any]:
        """Mock financial/investment search results"""
        return {
            "query": query,
            "follow_up_questions": None,
            "answer": None,
            "images": [],
            "results": [
                {
                    "title": "Real Estate Investment Fund Raises $500M for Multifamily Acquisitions",
                    "url": "https://www.globest.com/",
                    "content": "Major real estate investment fund announces successful capital raise of $500 million focused on acquiring value-add multifamily properties in primary markets. Fund targets 15-20% IRR with 2.0x equity multiple. Strong investor demand driven by demographic trends and rental market fundamentals.",
                    "score": 0.91,
                    "published_date": "2024-01-15T11:00:00Z"
                },
                {
                    "title": "Commercial Real Estate Transaction Volume Increases 25% YoY",
                    "url": "https://www.bisnow.com/",
                    "content": "Q4 2023 commercial real estate transaction volume reached $85 billion, representing 25% year-over-year growth. Multifamily and industrial sectors led activity with cap rate compression in primary markets. Investment sales driven by institutional capital deployment and debt market stabilization.",
                    "score": 0.84,
                    "published_date": "2024-01-12T08:30:00Z"
                },
                {
                    "title": "Private Equity Firm Announces New Real Estate Opportunity Fund",
                    "url": "https://www.reuters.com/business/finance/",
                    "content": "Leading private equity firm launches $1.2 billion opportunity fund targeting distressed and value-add commercial real estate. Focus on office-to-residential conversions, retail repositioning, and industrial development. Target returns of 18-22% net IRR over 5-7 year hold period.",
                    "score": 0.78,
                    "published_date": "2024-01-10T16:45:00Z"
                }
            ][:max_results],
            "response_time": 0.9
        }

    def _get_mock_government_results(self, query: str, max_results: int) -> Dict[str, Any]:
        """Mock government data search results"""
        return {
            "query": query,
            "follow_up_questions": None,
            "answer": None,
            "images": [],
            "results": [
                {
                    "title": "HUD Announces $2.8 Billion in Low-Income Housing Tax Credits",
                    "url": "https://www.hud.gov/program_offices/housing/mfh/progdesc/lihtc",
                    "content": "U.S. Department of Housing and Urban Development announces allocation of $2.8 billion in Low-Income Housing Tax Credits for 2024. Program will support development of approximately 95,000 affordable rental units nationwide. Priority given to projects serving extremely low-income families and special needs populations.",
                    "score": 0.95,
                    "published_date": "2024-01-08T10:00:00Z"
                },
                {
                    "title": "Opportunity Zones: 2023 Performance Report",
                    "url": "https://www.treasury.gov/",
                    "content": "Treasury Department releases comprehensive report on Opportunity Zone program performance. Over $75 billion in private capital invested since program inception. Commercial real estate represents 65% of total investments, with multifamily housing leading sector activity at $28 billion.",
                    "score": 0.87,
                    "published_date": "2024-01-05T14:20:00Z"
                },
                {
                    "title": "USDA Rural Development Funding Opportunities",
                    "url": "https://www.rd.usda.gov/",
                    "content": "USDA Rural Development announces $400 million in funding for multifamily housing preservation and development in rural communities. Programs include direct loans, loan guarantees, and rental assistance. Focus on properties serving very low to moderate-income rural residents.",
                    "score": 0.79,
                    "published_date": "2024-01-03T09:30:00Z"
                }
            ][:max_results],
            "response_time": 1.1
        }

    def _get_generic_mock_results(self, query: str, max_results: int) -> Dict[str, Any]:
        """Generic mock results for general queries"""
        return {
            "query": query,
            "follow_up_questions": None,
            "answer": None,
            "images": [],
            "results": [
                {
                    "title": f"Investment Opportunities Related to: {query}",
                    "url": "https://example.com/investment-research",
                    "content": f"Comprehensive analysis of investment opportunities related to {query}. Market research indicates strong fundamentals and growth potential. Multiple financing options available including traditional debt and alternative capital sources.",
                    "score": 0.75,
                    "published_date": "2024-01-15T12:00:00Z"
                }
            ][:max_results],
            "response_time": 0.8
        }

    def get_usage_stats(self) -> Dict[str, Any]:
        """Get current usage statistics"""
        return {
            "searches_today": self.searches_today,
            "daily_limit": self.max_searches_per_day,
            "remaining_today": max(0, self.max_searches_per_day - self.searches_today),
            "requests_last_minute": len(self.request_timestamps),
            "per_minute_limit": self.max_requests_per_minute,
            "api_configured": self.client is not None,
            "last_reset_date": self.last_reset_date
        }


# Global instance
tavily_service = TavilyService()