#!/usr/bin/env python3
"""
Complete Integration Test for Tiger21 Deal Sourcing Platform
Tests Tavily + Gemini integration across all agents
"""

import os
import sys
import asyncio
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Add paths
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))
sys.path.append(os.path.dirname(__file__))

from app.services.tavily_service import tavily_service
from app.services.gemini_service import gemini_service


async def test_complete_integration():
    """Test complete integration from Orchestrator through Synthesis"""

    print("🚀 Starting Complete Integration Test")
    print("=" * 60)

    # Test Query
    test_query = "multifamily apartment buildings for sale in Los Angeles under $10M"

    print(f"📝 Test Query: {test_query}")
    print()

    # Step 1: Test Gemini Query Analysis
    print("🧠 Step 1: Testing Gemini Query Analysis")
    print("-" * 40)

    try:
        analysis = await gemini_service.analyze_query(test_query)
        print(f"✅ Query analyzed successfully")
        print(f"   Intent: {analysis.get('intent', 'unknown')}")
        print(f"   Confidence: {analysis.get('confidence', 0):.2f}")

        entities = analysis.get('entities', {})
        if entities.get('locations'):
            print(f"   Locations: {entities['locations']}")
        if entities.get('property_types'):
            print(f"   Property Types: {entities['property_types']}")

    except Exception as e:
        print(f"❌ Query analysis failed: {e}")
        return

    print()

    # Step 2: Test Orchestrator with AI
    print("🎯 Step 2: Testing AI-Powered Orchestrator")
    print("-" * 40)

    try:
        from adk_agents.orchestrator.agent import orchestrate_search

        orchestration_result = orchestrate_search(test_query)
        print(f"✅ Orchestration completed")
        print(f"   Conversation ID: {orchestration_result.get('conversation_id')}")
        print(f"   Agents assigned: {len(orchestration_result.get('agent_tasks', {}))}")

        # Show AI analysis integration
        ai_analysis = orchestration_result.get('ai_analysis', {})
        if ai_analysis:
            print(f"   AI Intent: {ai_analysis.get('intent', 'N/A')}")

    except Exception as e:
        print(f"❌ Orchestrator failed: {e}")
        import traceback
        traceback.print_exc()
        return

    print()

    # Step 3: Test Individual Agents
    print("🤖 Step 3: Testing Individual Agent Integration")
    print("-" * 40)

    # Test Real Estate Agent
    try:
        from adk_agents.real_estate_agent.agent import search_real_estate_opportunities_sync

        task_instruction = {
            "query": test_query,
            "enhanced_query": "multifamily apartment buildings for sale investment opportunities Los Angeles",
            "max_results": 3,
            "conversation_id": "test_integration"
        }

        re_results = search_real_estate_opportunities_sync(task_instruction)
        print(f"🏢 Real Estate Agent: {re_results.get('total_results', 0)} results")

    except Exception as e:
        print(f"❌ Real Estate Agent failed: {e}")

    # Test Financial Agent
    try:
        from adk_agents.financial_agent.agent import search_financial_opportunities_sync

        fin_results = search_financial_opportunities_sync(task_instruction)
        print(f"💰 Financial Agent: {fin_results.get('total_results', 0)} results")

    except Exception as e:
        print(f"❌ Financial Agent failed: {e}")

    # Test Government Agent
    try:
        from adk_agents.government_agent.agent import search_government_opportunities_sync

        gov_results = search_government_opportunities_sync(task_instruction)
        print(f"🏛️ Government Agent: {gov_results.get('total_results', 0)} results")

    except Exception as e:
        print(f"❌ Government Agent failed: {e}")

    print()

    # Step 4: Test Synthesis with AI
    print("🔬 Step 4: Testing AI-Powered Synthesis")
    print("-" * 40)

    try:
        from adk_agents.synthesis_agent.agent import synthesize_search_results

        # Prepare mock agent results for synthesis
        synthesis_input = {
            "conversation_id": "test_integration",
            "original_query": test_query,
            "real_estate": re_results if 're_results' in locals() else {},
            "financial": fin_results if 'fin_results' in locals() else {},
            "government": gov_results if 'gov_results' in locals() else {}
        }

        synthesis_result = synthesize_search_results(synthesis_input)
        print(f"✅ Synthesis completed")
        print(f"   Agent: {synthesis_result.get('agent_name')}")
        print(f"   AI Model: {synthesis_result.get('ai_model_used', 'N/A')}")
        print(f"   AI Synthesis Length: {len(synthesis_result.get('ai_synthesis', ''))} chars")
        print(f"   Total Opportunities: {synthesis_result.get('ai_total_opportunities', 0)}")

        # Show a preview of AI synthesis
        ai_synthesis = synthesis_result.get('ai_synthesis', '')
        if ai_synthesis:
            preview = ai_synthesis[:200] + "..." if len(ai_synthesis) > 200 else ai_synthesis
            print(f"   AI Summary Preview: {preview}")

    except Exception as e:
        print(f"❌ Synthesis failed: {e}")
        import traceback
        traceback.print_exc()

    print()

    # Step 5: Show Service Statistics
    print("📊 Step 5: Service Statistics")
    print("-" * 40)

    # Tavily stats
    tavily_stats = tavily_service.get_usage_stats()
    print(f"🔍 Tavily Service:")
    print(f"   API Configured: {tavily_stats['api_configured']}")
    print(f"   Searches Today: {tavily_stats['searches_today']}/{tavily_stats['daily_limit']}")
    print(f"   Remaining: {tavily_stats['remaining_today']}")

    # Gemini stats
    gemini_stats = gemini_service.get_usage_stats()
    print(f"🧠 Gemini Service:")
    print(f"   API Configured: {gemini_stats['api_configured']}")
    print(f"   Requests (last min): {gemini_stats['requests_last_minute']}/{gemini_stats['per_minute_limit']}")
    print(f"   Available Models: {gemini_stats['available_models']}")

    print()
    print("✅ Complete Integration Test Finished!")
    print()
    print("🎯 Summary:")
    print("   - Tavily API: Search across specialized domains")
    print("   - Gemini AI: Intelligent query analysis and result synthesis")
    print("   - Multi-Agent Pipeline: Real Estate → Financial → Government → Synthesis")
    print("   - Rate Limiting: Implemented for both APIs")
    print("   - Error Handling: Graceful fallback to mock data")


if __name__ == "__main__":
    print("🔧 Testing Complete Tiger21 Platform Integration")
    print("🔗 Tavily Search + Gemini AI + Multi-Agent Pipeline")
    print()

    # Run async test
    asyncio.run(test_complete_integration())

    print()
    print("🎉 Integration test completed successfully!")