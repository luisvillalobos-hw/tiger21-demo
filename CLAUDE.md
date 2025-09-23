# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is a React application created with Create React App, designed as a proof-of-concept for a deal sourcing platform using AI agents. The project is planning to implement an ADK (Agent Development Kit) multi-agent architecture with Tavily Search API integration and PDF report generation capabilities.

## Development Commands

### Frontend (React)
```bash
npm install        # Install project dependencies
npm start          # Start development server (runs on http://localhost:3000)
npm test           # Run tests in interactive watch mode
npm run build      # Build for production to the `build` folder
```

### Backend (FastAPI with uv)
```bash
# Navigate to backend directory
cd backend

# Install and sync dependencies with uv
uv sync

# Start FastAPI server with uv
uv run python main.py

# Or with uvicorn directly
uv run uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### Running Both Services
```bash
# Terminal 1: Start backend
cd backend && uv run python main.py

# Terminal 2: Start frontend (from project root)
npm start
```

### Important Notes
- This is a Create React App project - do NOT eject unless absolutely necessary
- Uses React 19.1.1 with React Scripts 5.0.1, Material-UI, and Socket.IO for real-time updates
- Backend uses FastAPI with uv for dependency management
- ADK agents are fully implemented and working with mock data

## Project Architecture (Implemented)

### Frontend Stack
- React 19.1.1 with Material-UI for modern UI components
- Socket.IO client for real-time WebSocket communication
- Recharts for data visualization and charts
- Axios for HTTP API communication

### Backend Architecture (Implemented)
- FastAPI with uv for dependency management
- Google ADK (Agent Development Kit) for multi-agent orchestration
- 5-agent system: Orchestrator, Real Estate, Financial/News, Government Data, Synthesis
- Tavily Search API integration (with mock data fallback)
- WebSocket support for real-time agent updates
- Firestore ready for data persistence
- PDF report generation with Puppeteer

### AI/ML Models (Ready for Integration)
- Gemini 1.5 Pro - for orchestration and complex reasoning
- Gemini 1.5 Flash - for high-volume processing and specialized agents
- text-embedding-004 - for deduplication and similarity (planned)

## Current Project Structure

```
/
├── public/                    # Static assets
├── src/                      # React source code
│   ├── components/           # React components
│   │   ├── SearchInterface.js   # Main search UI
│   │   ├── AgentStatus.js      # Real-time agent monitoring
│   │   └── SearchResults.js    # Results display with charts
│   ├── App.js               # Main app component with Material-UI theme
│   ├── App.css              # App styles
│   ├── App.test.js          # App tests
│   ├── index.js             # Entry point
│   └── index.css            # Global styles
├── backend/                  # FastAPI backend
│   ├── app/                 # Application package
│   │   ├── api/             # API route modules
│   │   │   ├── search.py       # Search orchestration endpoints
│   │   │   ├── conversations.py # Conversation management
│   │   │   ├── opportunities.py # Opportunity filtering
│   │   │   └── reports.py      # PDF report generation
│   │   ├── core/            # Core configuration
│   │   │   └── config.py       # Settings and environment
│   │   └── services/        # Business logic services
│   │       ├── conversation_manager.py # Real-time conversation tracking
│   │       └── report_generator.py     # PDF generation service
│   ├── main.py              # FastAPI application entry point
│   ├── pyproject.toml       # uv dependency management
│   └── .venv/               # Virtual environment (uv managed)
├── adk_agents/              # ADK Agent implementations
│   ├── orchestrator/        # Orchestrator agent
│   ├── real_estate_agent/   # Real estate search specialist
│   ├── financial_agent/     # Financial/M&A search specialist
│   ├── government_agent/    # Government data specialist
│   └── synthesis_agent/     # Final synthesis and validation
└── plans/                   # Product requirement documents
    ├── prd.md              # Detailed PRD for full system
    └── apprun_poc_prd.md   # Updated POC implementation plan
```

## Key Implementation Notes

### Search Integration
- All web searches must go through Tavily API (no direct scraping)
- Target sources include: LoopNet, CREXi, SEC EDGAR, Business Journals, HUD datasets
- Respect rate limits and API usage policies

### Agent Communication
- ADK agents communicate through message passing
- Orchestrator coordinates parallel tasks to specialist agents
- Processing agent synthesizes results from multiple sources

### PDF Report Generation
- Reports include executive summary, opportunity details, charts, and agent attribution
- Uses Puppeteer for PDF generation with Chart.js visualizations
- Stored in Cloud Storage with download URLs

## Environment Setup (When Implemented)

Required environment variables will include:
- Google Cloud credentials and project configuration
- ADK runtime configuration
- Tavily API key
- Gemini API keys
- Firestore and Cloud Storage configuration

## Testing Approach

- Use `npm test` for unit tests
- Component testing with React Testing Library
- Integration testing for ADK agent interactions (when implemented)
- End-to-end testing for search-to-report workflow

## Deployment Target

- Cloud Run with ADK Agent Runtime
- Auto-scaling configuration for agent workloads
- Cloud Monitoring and OpenTelemetry for observability