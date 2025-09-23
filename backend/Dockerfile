FROM python:3.12-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Install uv for fast Python package management
COPY --from=ghcr.io/astral-sh/uv:latest /uv /bin/uv

# Copy dependency files
COPY backend/pyproject.toml ./
COPY backend/uv.lock ./

# Install dependencies
RUN uv sync --frozen

# Copy backend application code
COPY backend/ .

# Copy ADK agents from project root
COPY adk_agents/ ./adk_agents/

# Expose port
EXPOSE 8000

# Run the application with Socket.IO support
CMD ["uv", "run", "uvicorn", "main:socket_app", "--host", "0.0.0.0", "--port", "8000"]