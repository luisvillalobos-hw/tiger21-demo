"""
Reports API endpoints for generating PDF reports
"""

from fastapi import APIRouter, HTTPException, BackgroundTasks
from fastapi.responses import FileResponse
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field
from datetime import datetime
import os
import json

from app.services.conversation_manager import conversation_manager
from app.services.report_generator import ReportGenerator

router = APIRouter()

# Initialize report generator
report_generator = ReportGenerator()

class ReportRequest(BaseModel):
    """Report generation request model"""
    conversation_id: str = Field(..., description="Conversation ID to generate report from")
    title: Optional[str] = Field(None, description="Custom report title")
    include_charts: bool = Field(default=True, description="Include charts in report")
    sections: Optional[List[str]] = Field(
        default=["executive_summary", "opportunities", "market_analysis", "agent_performance"],
        description="Sections to include in report"
    )

class ReportResponse(BaseModel):
    """Report response model"""
    report_id: str
    status: str
    message: str
    pdf_url: Optional[str] = None

class SavedReport(BaseModel):
    """Saved report model"""
    report_id: str
    conversation_id: str
    title: str
    created_at: str
    status: str
    pdf_url: Optional[str] = None

# In-memory storage for reports (in production, use database)
reports_storage: Dict[str, Dict[str, Any]] = {}

@router.post("/generate", response_model=ReportResponse)
async def generate_report(
    request: ReportRequest,
    background_tasks: BackgroundTasks
):
    """
    Generate a PDF report from conversation results

    This endpoint triggers PDF generation in the background.
    """
    # Validate conversation exists and is completed
    conversation = conversation_manager.get_conversation(request.conversation_id)

    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")

    if conversation.get("status") != "completed":
        raise HTTPException(
            status_code=400,
            detail="Cannot generate report for incomplete conversation"
        )

    # Generate report ID
    report_id = f"report_{request.conversation_id}_{int(datetime.now().timestamp())}"

    # Initialize report record
    report_record = {
        "report_id": report_id,
        "conversation_id": request.conversation_id,
        "title": request.title or f"Investment Opportunities Report - {conversation.get('query', '')}",
        "created_at": datetime.now().isoformat(),
        "status": "generating",
        "pdf_url": None,
        "sections": request.sections,
        "include_charts": request.include_charts
    }
    reports_storage[report_id] = report_record

    # Schedule background PDF generation
    background_tasks.add_task(
        generate_pdf_report,
        report_id,
        conversation,
        request
    )

    return ReportResponse(
        report_id=report_id,
        status="generating",
        message="Report generation started",
        pdf_url=None
    )

async def generate_pdf_report(
    report_id: str,
    conversation: Dict[str, Any],
    request: ReportRequest
):
    """
    Generate PDF report in background

    This function uses the report generator service to create
    a PDF from the conversation results.
    """
    try:
        # Extract data from conversation
        final_report = conversation.get("data", {}).get("final_report", {})
        opportunities = final_report.get("opportunities", [])
        executive_summary = final_report.get("executive_summary", {})
        market_analysis = final_report.get("market_analysis", {})
        agent_performance = final_report.get("agent_performance", {})

        # Prepare report data
        report_data = {
            "title": request.title or f"Investment Opportunities Report",
            "query": conversation.get("query", ""),
            "generated_at": datetime.now().isoformat(),
            "conversation_id": request.conversation_id,
            "sections": {},
            "total_opportunities": len(opportunities),
            "opportunities": opportunities[:15]  # Top 15 for report
        }

        # Add requested sections
        if "executive_summary" in request.sections:
            report_data["sections"]["executive_summary"] = executive_summary

        if "opportunities" in request.sections:
            report_data["sections"]["opportunities"] = {
                "items": opportunities,
                "count": len(opportunities),
                "average_confidence": sum(o.get("confidence_score", 0) for o in opportunities) / len(opportunities) if opportunities else 0
            }

        if "market_analysis" in request.sections:
            report_data["sections"]["market_analysis"] = market_analysis

        if "agent_performance" in request.sections:
            report_data["sections"]["agent_performance"] = agent_performance

        # Generate PDF (simplified for now - would use Puppeteer in production)
        pdf_path = await report_generator.generate_pdf(report_id, report_data, request.include_charts)

        # Update report record
        reports_storage[report_id]["status"] = "completed"
        reports_storage[report_id]["pdf_url"] = f"/api/reports/{report_id}/download"
        reports_storage[report_id]["pdf_path"] = pdf_path
        reports_storage[report_id]["completed_at"] = datetime.now().isoformat()

    except Exception as e:
        # Update report record with error
        reports_storage[report_id]["status"] = "failed"
        reports_storage[report_id]["error"] = str(e)
        print(f"Report generation failed: {e}")

@router.get("/{report_id}", response_model=SavedReport)
async def get_report(report_id: str):
    """Get report status and metadata"""
    report = reports_storage.get(report_id)

    if not report:
        raise HTTPException(status_code=404, detail="Report not found")

    return SavedReport(
        report_id=report["report_id"],
        conversation_id=report["conversation_id"],
        title=report["title"],
        created_at=report["created_at"],
        status=report["status"],
        pdf_url=report.get("pdf_url")
    )

@router.get("/{report_id}/download")
async def download_report(report_id: str):
    """Download generated PDF report"""
    report = reports_storage.get(report_id)

    if not report:
        raise HTTPException(status_code=404, detail="Report not found")

    if report["status"] != "completed":
        raise HTTPException(
            status_code=400,
            detail=f"Report is {report['status']}, not available for download"
        )

    pdf_path = report.get("pdf_path")
    if not pdf_path or not os.path.exists(pdf_path):
        # For demo, return a JSON representation
        return {
            "message": "PDF generation not fully implemented",
            "report_data": report,
            "download_url": "Would be actual PDF file in production"
        }

    return FileResponse(
        pdf_path,
        media_type="application/pdf",
        filename=f"report_{report_id}.pdf"
    )

@router.get("/", response_model=List[SavedReport])
async def list_reports(limit: int = 50):
    """List all generated reports"""
    reports = list(reports_storage.values())

    # Sort by created_at descending
    reports.sort(key=lambda x: x.get("created_at", ""), reverse=True)

    return [
        SavedReport(
            report_id=r["report_id"],
            conversation_id=r["conversation_id"],
            title=r["title"],
            created_at=r["created_at"],
            status=r["status"],
            pdf_url=r.get("pdf_url")
        )
        for r in reports[:limit]
    ]

@router.delete("/{report_id}")
async def delete_report(report_id: str):
    """Delete a report"""
    report = reports_storage.get(report_id)

    if not report:
        raise HTTPException(status_code=404, detail="Report not found")

    # Delete PDF file if exists
    pdf_path = report.get("pdf_path")
    if pdf_path and os.path.exists(pdf_path):
        os.remove(pdf_path)

    # Remove from storage
    del reports_storage[report_id]

    return {"message": f"Report {report_id} deleted"}