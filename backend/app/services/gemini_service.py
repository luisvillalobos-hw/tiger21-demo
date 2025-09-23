"""
Google Gemini AI Service
Centralized service for handling Gemini AI requests with rate limiting and error handling
"""

import os
import time
import asyncio
from typing import Dict, List, Any, Optional, Union
import google.generativeai as genai
from google.generativeai.types import HarmCategory, HarmBlockThreshold
from dotenv import load_dotenv
import logging

load_dotenv()

logger = logging.getLogger(__name__)


class GeminiService:
    """
    Centralized Gemini AI service with rate limiting and error handling
    """

    def __init__(self):
        self.api_key = os.getenv('GOOGLE_API_KEY')
        self.configured = False

        # Rate limiting (Gemini free tier: 15 requests per minute)
        self.max_requests_per_minute = 15
        self.request_timestamps = []

        # Model configurations
        self.models = {
            'pro': 'gemini-1.5-pro',      # For complex tasks, orchestration
            'flash': 'gemini-1.5-flash'   # For faster, simpler tasks
        }

        if self.api_key:
            try:
                genai.configure(api_key=self.api_key)
                self.configured = True
                logger.info("Gemini AI service initialized successfully")
            except Exception as e:
                logger.error(f"Failed to initialize Gemini service: {e}")
                self.configured = False
        else:
            logger.warning("GOOGLE_API_KEY not found, Gemini service disabled")

    def _check_rate_limits(self) -> bool:
        """Check if we're within rate limits"""
        current_time = time.time()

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

    async def generate_text(
        self,
        prompt: str,
        model_type: str = "flash",
        temperature: float = 0.7,
        max_tokens: int = 1000,
        system_instruction: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Generate text using Gemini AI

        Args:
            prompt: Input prompt for text generation
            model_type: "pro" or "flash" for model selection
            temperature: Controls randomness (0.0-1.0)
            max_tokens: Maximum tokens to generate
            system_instruction: System-level instruction for the model

        Returns:
            Generation result dictionary
        """

        if not self.configured:
            return {
                "text": "AI service not configured",
                "usage": {"input_tokens": 0, "output_tokens": 0},
                "model": "mock",
                "finish_reason": "error"
            }

        if not self._check_rate_limits():
            return {
                "text": "Rate limit exceeded, please try again later",
                "usage": {"input_tokens": 0, "output_tokens": 0},
                "model": model_type,
                "finish_reason": "rate_limit"
            }

        try:
            self._record_request()

            # Get model
            model_name = self.models.get(model_type, self.models['flash'])

            # Configure generation settings
            generation_config = genai.GenerationConfig(
                temperature=temperature,
                max_output_tokens=max_tokens,
                top_p=0.8,
                top_k=40
            )

            # Configure safety settings (less restrictive for business content)
            safety_settings = [
                {
                    "category": HarmCategory.HARM_CATEGORY_HARASSMENT,
                    "threshold": HarmBlockThreshold.BLOCK_MEDIUM_AND_ABOVE
                },
                {
                    "category": HarmCategory.HARM_CATEGORY_HATE_SPEECH,
                    "threshold": HarmBlockThreshold.BLOCK_MEDIUM_AND_ABOVE
                },
                {
                    "category": HarmCategory.HARM_CATEGORY_SEXUALLY_EXPLICIT,
                    "threshold": HarmBlockThreshold.BLOCK_MEDIUM_AND_ABOVE
                },
                {
                    "category": HarmCategory.HARM_CATEGORY_DANGEROUS_CONTENT,
                    "threshold": HarmBlockThreshold.BLOCK_MEDIUM_AND_ABOVE
                }
            ]

            # Create model with system instruction if provided
            if system_instruction:
                model = genai.GenerativeModel(
                    model_name=model_name,
                    generation_config=generation_config,
                    safety_settings=safety_settings,
                    system_instruction=system_instruction
                )
            else:
                model = genai.GenerativeModel(
                    model_name=model_name,
                    generation_config=generation_config,
                    safety_settings=safety_settings
                )

            logger.info(f"Generating text with {model_name}...")

            # Generate response
            response = model.generate_content(prompt)

            # Process response
            if response.text:
                result = {
                    "text": response.text,
                    "model": model_name,
                    "finish_reason": "stop"
                }

                # Add usage information if available
                if hasattr(response, 'usage_metadata'):
                    result["usage"] = {
                        "input_tokens": response.usage_metadata.prompt_token_count,
                        "output_tokens": response.usage_metadata.candidates_token_count,
                        "total_tokens": response.usage_metadata.total_token_count
                    }
                else:
                    result["usage"] = {"input_tokens": 0, "output_tokens": 0}

                logger.info(f"Generated {len(response.text)} characters")
                return result

            else:
                logger.warning("Empty response from Gemini")
                return {
                    "text": "No response generated",
                    "usage": {"input_tokens": 0, "output_tokens": 0},
                    "model": model_name,
                    "finish_reason": "empty"
                }

        except Exception as e:
            logger.error(f"Gemini generation failed: {e}")
            return {
                "text": f"Generation failed: {str(e)}",
                "usage": {"input_tokens": 0, "output_tokens": 0},
                "model": model_type,
                "finish_reason": "error"
            }

    async def analyze_query(self, query: str) -> Dict[str, Any]:
        """
        Analyze a user query to understand intent and extract key information

        Args:
            query: User query to analyze

        Returns:
            Analysis results with intent, entities, and search suggestions
        """

        system_instruction = """
You are a query analysis expert for a real estate investment platform.
Analyze user queries to understand:

1. Intent: What type of information they're looking for
2. Entities: Locations, property types, financial metrics mentioned
3. Search strategy: How to best search for this information
4. Agent assignment: Which specialized agents should handle this

Respond with structured JSON only.
"""

        prompt = f"""
Analyze this real estate investment query: "{query}"

Provide analysis in this JSON format:
{{
    "intent": "search_properties|research_market|analyze_deal|find_funding|general_question",
    "confidence": 0.0-1.0,
    "entities": {{
        "locations": ["city, state", ...],
        "property_types": ["multifamily", "office", "retail", "industrial", ...],
        "financial_metrics": ["cap_rate", "noi", "price_range", ...],
        "investment_focus": ["value_add", "core", "development", ...]
    }},
    "search_strategy": {{
        "primary_domains": ["real_estate", "financial", "government"],
        "search_terms": ["enhanced search query"],
        "expected_sources": ["loopnet.com", "sec.gov", ...]
    }},
    "agent_assignment": {{
        "real_estate": true|false,
        "financial": true|false,
        "government": true|false,
        "priority_order": ["agent1", "agent2", ...]
    }}
}}
"""

        result = await self.generate_text(
            prompt=prompt,
            model_type="flash",
            temperature=0.3,
            max_tokens=800,
            system_instruction=system_instruction
        )

        try:
            import json
            analysis = json.loads(result["text"])
            analysis["_raw_response"] = result
            return analysis
        except json.JSONDecodeError:
            logger.warning("Failed to parse query analysis JSON")
            return {
                "intent": "general_question",
                "confidence": 0.5,
                "entities": {},
                "search_strategy": {"primary_domains": ["real_estate"]},
                "agent_assignment": {"real_estate": True},
                "_raw_response": result
            }

    async def synthesize_results(
        self,
        query: str,
        agent_results: Dict[str, Any],
        conversation_context: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Synthesize results from multiple agents into a coherent response

        Args:
            query: Original user query
            agent_results: Results from different search agents
            conversation_context: Previous conversation context

        Returns:
            Synthesized response with summary and recommendations
        """

        system_instruction = """
You are a senior real estate investment advisor. Synthesize search results from multiple agents into a comprehensive, actionable investment report.

Focus on:
1. Key opportunities identified across all sources
2. Financial metrics and investment potential
3. Risk factors and due diligence items
4. Next steps and recommendations

Write in professional, confident tone suitable for institutional investors.
"""

        # Prepare context
        context = ""
        if conversation_context:
            context = f"Previous conversation context: {conversation_context.get('summary', '')}\n\n"

        # Format agent results
        results_summary = ""
        total_opportunities = 0

        for agent_name, results in agent_results.items():
            if results and results.get('results'):
                count = len(results['results'])
                total_opportunities += count
                results_summary += f"\n{agent_name.title()} Agent found {count} relevant items:\n"

                for i, item in enumerate(results['results'][:3], 1):  # Top 3 per agent
                    title = item.get('title', 'Untitled')
                    content = item.get('content', '')[:200]
                    results_summary += f"{i}. {title}\n   {content}...\n"

        prompt = f"""
{context}User Query: "{query}"

Search Results Summary:
{results_summary}

Total opportunities found: {total_opportunities}

Please provide a comprehensive investment analysis and synthesis including:

1. **Executive Summary** (2-3 sentences)
2. **Key Opportunities** (3-5 top opportunities with details)
3. **Market Analysis** (trends and insights from the data)
4. **Financial Highlights** (cap rates, pricing, returns mentioned)
5. **Risk Considerations** (potential concerns or red flags)
6. **Recommended Next Steps** (specific actions to take)

Format the response as a professional investment memo.
"""

        result = await self.generate_text(
            prompt=prompt,
            model_type="pro",
            temperature=0.4,
            max_tokens=2000,
            system_instruction=system_instruction
        )

        return {
            "synthesis": result["text"],
            "total_opportunities": total_opportunities,
            "agents_used": list(agent_results.keys()),
            "model_used": result.get("model"),
            "usage": result.get("usage", {}),
            "_raw_response": result
        }

    def get_usage_stats(self) -> Dict[str, Any]:
        """Get current usage statistics"""
        return {
            "requests_last_minute": len(self.request_timestamps),
            "per_minute_limit": self.max_requests_per_minute,
            "remaining_capacity": max(0, self.max_requests_per_minute - len(self.request_timestamps)),
            "api_configured": self.configured,
            "available_models": list(self.models.values()) if self.configured else []
        }


# Global instance
gemini_service = GeminiService()