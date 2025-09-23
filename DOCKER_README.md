# Tiger21 Deal Sourcing Platform - Docker Setup

This guide explains how to run the Tiger21 Deal Sourcing Platform using Docker with secure API key handling.

## Prerequisites

- Docker Desktop installed and running
- API keys configured in `.env` file (see `.env` file in project root)

## Required API Keys

The application requires the following API keys to be set in the `.env` file:

```bash
# Google AI/Cloud Configuration
GOOGLE_API_KEY=your_google_api_key_here
GOOGLE_CLOUD_PROJECT=your_project_id

# Tavily Search API
TAVILY_API_KEY=your_tavily_api_key_here

# ADK Configuration
ADK_RUNTIME_MODE=development
ADK_LOG_LEVEL=INFO
```

## Quick Start

1. **Build and start the application:**
   ```bash
   docker-compose up --build
   ```

2. **Access the application:**
   - Frontend: http://localhost:3000
   - Backend API: http://localhost:8000
   - API Documentation: http://localhost:8000/docs

## Development Mode

For development with hot reloading:

```bash
docker-compose -f docker-compose.yml -f docker-compose.dev.yml up --build
```

## Services

### Backend Service
- **Port:** 8000
- **Features:**
  - FastAPI with automatic OpenAPI documentation
  - Multi-agent search system (Real Estate, Financial, Government)
  - AI-powered query analysis and result synthesis
  - Real-time WebSocket updates
  - Rate limiting and error handling

### Frontend Service
- **Port:** 3000 (production) / 3000 (development)
- **Features:**
  - React application with Material-UI
  - Real-time search interface
  - Agent status monitoring
  - PDF report generation
  - Responsive design

## API Integration

The Dockerized application includes:

- **Tavily Search API:** Real web search across specialized domains
- **Google Gemini AI:** Intelligent query analysis and result synthesis
- **Secure environment variable handling:** API keys are loaded securely

## Architecture

```
┌─────────────────┐    ┌──────────────────┐
│   Frontend      │    │    Backend       │
│   (React)       │────│   (FastAPI)      │
│   Port: 3000    │    │   Port: 8000     │
└─────────────────┘    └──────────────────┘
                              │
                              ▼
                    ┌──────────────────┐
                    │   ADK Agents     │
                    │   Multi-Agent    │
                    │   Search System  │
                    └──────────────────┘
                              │
                              ▼
                    ┌──────────────────┐
                    │   External APIs  │
                    │   • Tavily       │
                    │   • Google AI    │
                    └──────────────────┘
```

## Environment Variables

All sensitive API keys are handled through environment variables:

- `TAVILY_API_KEY`: Tavily search API key
- `GOOGLE_API_KEY`: Google AI/Gemini API key
- `GOOGLE_CLOUD_PROJECT`: Google Cloud project ID

## Health Checks

Both services include health checks:

- Backend: `curl -f http://localhost:8000/api/health`
- Frontend: `curl -f http://localhost:80`

## Troubleshooting

1. **API Key Issues:** Ensure `.env` file exists with valid API keys
2. **Port Conflicts:** Stop any running services on ports 3000 and 8000
3. **Build Issues:** Run `docker-compose down -v` to clean up volumes

## Stopping the Application

```bash
docker-compose down
```

To remove all containers and volumes:
```bash
docker-compose down -v
```

## Production Deployment

For production deployment, use the standard docker-compose.yml which:
- Serves optimized React build through nginx
- Includes proper health checks
- Uses production-ready configurations