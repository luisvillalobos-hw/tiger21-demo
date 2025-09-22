"""
Report Generator Service for creating PDF reports
"""

import os
import json
from typing import Dict, Any, List
from datetime import datetime
import tempfile

class ReportGenerator:
    """Generate PDF reports from conversation data"""

    def __init__(self):
        # Create reports directory if not exists
        self.reports_dir = os.path.join(os.path.dirname(__file__), "../../reports")
        os.makedirs(self.reports_dir, exist_ok=True)

    async def generate_pdf(
        self,
        report_id: str,
        report_data: Dict[str, Any],
        include_charts: bool = True
    ) -> str:
        """
        Generate PDF report

        In production, this would use Puppeteer to generate actual PDF.
        For now, creates a JSON file as placeholder.
        """
        # Create report filename
        report_filename = f"{report_id}.json"  # Would be .pdf in production
        report_path = os.path.join(self.reports_dir, report_filename)

        # Format report data
        formatted_report = self._format_report_data(report_data, include_charts)

        # Save report (in production, would generate actual PDF)
        with open(report_path, 'w') as f:
            json.dump(formatted_report, f, indent=2, default=str)

        return report_path

    def _format_report_data(
        self,
        report_data: Dict[str, Any],
        include_charts: bool
    ) -> Dict[str, Any]:
        """Format report data for PDF generation"""

        formatted = {
            "title": report_data.get("title", "Investment Opportunities Report"),
            "generated_at": report_data.get("generated_at", datetime.now().isoformat()),
            "metadata": {
                "query": report_data.get("query", ""),
                "conversation_id": report_data.get("conversation_id", ""),
                "total_opportunities": report_data.get("total_opportunities", 0)
            },
            "sections": []
        }

        # Executive Summary Section
        if "executive_summary" in report_data.get("sections", {}):
            exec_summary = report_data["sections"]["executive_summary"]
            formatted["sections"].append({
                "type": "executive_summary",
                "title": "Executive Summary",
                "content": {
                    "search_overview": exec_summary.get("search_overview", ""),
                    "total_opportunities": exec_summary.get("total_opportunities", 0),
                    "high_grade_opportunities": exec_summary.get("high_grade_opportunities", 0),
                    "key_findings": exec_summary.get("key_findings", []),
                    "data_confidence": exec_summary.get("data_confidence", 0)
                }
            })

        # Opportunities Section
        if "opportunities" in report_data.get("sections", {}):
            opportunities = report_data["sections"]["opportunities"]
            formatted["sections"].append({
                "type": "opportunities",
                "title": "Investment Opportunities",
                "content": {
                    "count": opportunities.get("count", 0),
                    "average_confidence": round(opportunities.get("average_confidence", 0), 3),
                    "items": self._format_opportunities(opportunities.get("items", [])[:10])
                }
            })

        # Market Analysis Section
        if "market_analysis" in report_data.get("sections", {}):
            market = report_data["sections"]["market_analysis"]
            formatted["sections"].append({
                "type": "market_analysis",
                "title": "Market Analysis",
                "content": {
                    "investment_patterns": market.get("investment_patterns", []),
                    "geographic_trends": market.get("geographic_trends", {}),
                    "timing_analysis": market.get("timing_analysis", {})
                }
            })

        # Agent Performance Section
        if "agent_performance" in report_data.get("sections", {}):
            performance = report_data["sections"]["agent_performance"]
            formatted["sections"].append({
                "type": "agent_performance",
                "title": "Agent Performance Analysis",
                "content": self._format_agent_performance(performance)
            })

        # Charts Data (if requested)
        if include_charts:
            formatted["charts"] = self._generate_chart_data(report_data)

        return formatted

    def _format_opportunities(self, opportunities: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Format opportunities for report"""
        formatted_opps = []

        for opp in opportunities:
            formatted_opp = {
                "title": opp.get("title", "Untitled"),
                "summary": opp.get("content", opp.get("summary", ""))[:200],
                "source": {
                    "url": opp.get("url", ""),
                    "domain": opp.get("domain", ""),
                    "type": opp.get("data_source_type", "")
                },
                "metrics": {
                    "confidence_score": round(opp.get("confidence_score", 0), 3),
                    "composite_score": round(opp.get("composite_score", 0), 3) if opp.get("composite_score") else None,
                    "investment_grade": opp.get("investment_grade", "Unknown")
                },
                "discovery": {
                    "agent": opp.get("discovering_agent", "Unknown"),
                    "timestamp": opp.get("timestamp", "")
                }
            }

            # Add specialized analysis if available
            if opp.get("real_estate_analysis"):
                formatted_opp["real_estate_analysis"] = opp["real_estate_analysis"]
            if opp.get("financial_analysis"):
                formatted_opp["financial_analysis"] = opp["financial_analysis"]
            if opp.get("government_analysis"):
                formatted_opp["government_analysis"] = opp["government_analysis"]

            formatted_opps.append(formatted_opp)

        return formatted_opps

    def _format_agent_performance(self, performance: Dict[str, Any]) -> Dict[str, Any]:
        """Format agent performance data"""
        formatted = {}

        for agent_type, data in performance.items():
            if isinstance(data, dict):
                formatted[agent_type] = {
                    "results_quality": round(data.get("results_quality", 0), 3),
                    "specialization_value": round(data.get("specialization_value", 0), 3),
                    "collaboration_score": round(data.get("collaboration_score", 0), 3)
                }

        return formatted

    def _generate_chart_data(self, report_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Generate chart data for the report"""
        charts = []
        opportunities = report_data.get("opportunities", [])

        if not opportunities:
            return charts

        # Investment Grade Distribution
        grade_distribution = {}
        for opp in opportunities:
            grade = opp.get("investment_grade", "Unknown")
            grade_distribution[grade] = grade_distribution.get(grade, 0) + 1

        charts.append({
            "type": "pie",
            "title": "Investment Grade Distribution",
            "data": [
                {"label": grade, "value": count}
                for grade, count in grade_distribution.items()
            ]
        })

        # Agent Contributions
        agent_contributions = {}
        for opp in opportunities:
            agent = opp.get("discovering_agent", "Unknown")
            agent_contributions[agent] = agent_contributions.get(agent, 0) + 1

        charts.append({
            "type": "bar",
            "title": "Opportunities by Agent",
            "data": [
                {"label": agent, "value": count}
                for agent, count in agent_contributions.items()
            ]
        })

        # Confidence Score Distribution
        confidence_ranges = {
            "0-0.3": 0,
            "0.3-0.5": 0,
            "0.5-0.7": 0,
            "0.7-0.9": 0,
            "0.9-1.0": 0
        }

        for opp in opportunities:
            score = opp.get("confidence_score", 0)
            if score < 0.3:
                confidence_ranges["0-0.3"] += 1
            elif score < 0.5:
                confidence_ranges["0.3-0.5"] += 1
            elif score < 0.7:
                confidence_ranges["0.5-0.7"] += 1
            elif score < 0.9:
                confidence_ranges["0.7-0.9"] += 1
            else:
                confidence_ranges["0.9-1.0"] += 1

        charts.append({
            "type": "bar",
            "title": "Confidence Score Distribution",
            "data": [
                {"label": range_label, "value": count}
                for range_label, count in confidence_ranges.items()
            ]
        })

        return charts