#!/usr/bin/env python3
"""
Test script for Tavily API integration
"""

import os
import sys
import asyncio
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Add backend to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

from app.services.tavily_service import tavily_service


async def test_tavily_integration():
    """Test the Tavily service integration"""

    print("🔍 Testing Tavily API Integration")
    print("=" * 50)

    # Check if API key is configured
    api_key = os.getenv('TAVILY_API_KEY')
    if api_key:
        print(f"✅ API Key configured: {api_key[:12]}...")
    else:
        print("❌ No API key found, will use mock data")

    # Test basic search
    print("\n🧪 Testing basic search...")
    try:
        results = await tavily_service.search(
            query="multifamily real estate investment Los Angeles",
            max_results=3
        )

        print(f"✅ Search completed")
        print(f"📊 Results: {len(results.get('results', []))} items found")

        # Display first result
        if results.get('results'):
            first_result = results['results'][0]
            print(f"\n📰 First result:")
            print(f"   Title: {first_result.get('title', 'N/A')}")
            print(f"   URL: {first_result.get('url', 'N/A')}")
            print(f"   Score: {first_result.get('score', 'N/A')}")
            print(f"   Content: {first_result.get('content', 'N/A')[:100]}...")

    except Exception as e:
        print(f"❌ Search failed: {e}")

    # Test domain-specific search
    print("\n🏢 Testing domain-specific search...")
    try:
        results = await tavily_service.search(
            query="commercial real estate investment opportunities",
            max_results=2,
            include_domains=["loopnet.com", "crexi.com"]
        )

        print(f"✅ Domain search completed")
        print(f"📊 Results: {len(results.get('results', []))} items found")

    except Exception as e:
        print(f"❌ Domain search failed: {e}")

    # Show usage stats
    print("\n📈 Usage Statistics:")
    stats = tavily_service.get_usage_stats()
    for key, value in stats.items():
        print(f"   {key}: {value}")

    print("\n✅ Tavily integration test completed!")


def test_agent_integration():
    """Test agent integration with Tavily"""

    print("\n🤖 Testing Agent Integration")
    print("=" * 50)

    # Add adk_agents to path
    sys.path.append(os.path.dirname(__file__))

    try:
        from adk_agents.real_estate_agent.agent import search_real_estate_opportunities_sync

        print("🏢 Testing Real Estate Agent...")

        task_instruction = {
            "query": "multifamily investment opportunities",
            "enhanced_query": "multifamily apartment buildings for sale investment opportunities",
            "max_results": 2,
            "conversation_id": "test_001"
        }

        result = search_real_estate_opportunities_sync(task_instruction)

        print(f"✅ Real Estate Agent completed")
        print(f"📊 Agent: {result.get('agent_name')}")
        print(f"📊 Results: {result.get('total_results')} items")
        print(f"📊 Status: {result.get('agent_status')}")

    except Exception as e:
        print(f"❌ Agent test failed: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    print("🚀 Starting Tavily Integration Test")

    # Test async functionality
    asyncio.run(test_tavily_integration())

    # Test agent integration
    test_agent_integration()

    print("\n🎉 All tests completed!")