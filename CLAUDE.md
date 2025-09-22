# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is a React application created with Create React App, designed as a proof-of-concept for a deal sourcing platform using AI agents. The project is planning to implement an ADK (Agent Development Kit) multi-agent architecture with Tavily Search API integration and PDF report generation capabilities.

## Development Commands

### Core Commands
- `npm install` - Install project dependencies
- `npm start` - Start development server (runs on http://localhost:3000)
- `npm test` - Run tests in interactive watch mode
- `npm run build` - Build for production to the `build` folder

### Important Notes
- This is a Create React App project - do NOT eject unless absolutely necessary
- The project uses React 19.1.1 with React Scripts 5.0.1
- Testing library includes @testing-library/react, @testing-library/jest-dom, and @testing-library/user-event

## Project Architecture (Planned)

### Frontend Stack
- React with TypeScript (planned migration from JavaScript)
- AppRun framework for state management
- Tailwind CSS for styling

### Backend Architecture (Planned)
- Node.js/Express API server
- Google ADK (Agent Development Kit) for multi-agent orchestration
- 4-agent system: Orchestrator Agent, Real Estate Agent, Financial/News Agent, Processing Agent
- Tavily Search API for web searching across multiple sources
- Firestore for data persistence
- Cloud Storage for PDF reports

### AI/ML Models (Planned via GCP Model Garden)
- Gemini 1.5 Pro - for orchestration and complex reasoning
- Gemini 1.5 Flash - for high-volume processing and specialized agents
- text-embedding-004 - for deduplication and similarity

## Current Project Structure

```
/
├── public/           # Static assets
├── src/             # React source code
│   ├── App.js       # Main app component
│   ├── App.css      # App styles
│   ├── App.test.js  # App tests
│   ├── index.js     # Entry point
│   └── index.css    # Global styles
└── plans/           # Product requirement documents
    ├── prd.md       # Detailed PRD for full system
    └── apprun_poc_prd.md # Focused POC implementation plan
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