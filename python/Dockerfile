
# Stage 1: Shared Python base
FROM python:3.13-slim AS base

# Stage 2: Build dependencies and application environment
FROM base AS builder

# Copy uv into the builder only.
COPY --from=ghcr.io/astral-sh/uv:0.11.16 /uv /uvx /bin/

WORKDIR /app

ENV UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy

# Install dependencies without installing the project yet.
COPY pyproject.toml uv.lock .python-version ./
RUN uv sync --frozen --no-dev --no-install-project

# Copy source and install the project.
COPY src/ ./src/
RUN uv sync --frozen --no-dev

# Stage 3: Minimal runtime image
FROM base AS runtime

# Create a dedicated non-root user and group.
RUN groupadd --system app && \
    useradd --system --gid app --create-home app

WORKDIR /app

# Runtime configuration
ENV MCP_TRANSPORT=streamable-http \
    MCP_HOST=0.0.0.0 \
    MCP_PORT=8000 \
    MCP_PATH=/mcp \
    PATH="/app/.venv/bin:$PATH"

# Copy application files and assign ownership to app.
COPY --from=builder --chown=app:app /app/.venv /app/.venv
COPY --from=builder --chown=app:app /app/src ./src

# Run the application without root privileges.
USER app

EXPOSE 10000

HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
    CMD ["python", "-c", "import os, urllib.request; port = os.getenv('PORT', os.getenv('MCP_PORT', '8000')); urllib.request.urlopen(f'http://127.0.0.1:{port}/health', timeout=3)"]
    
CMD ["python", "-m", "developer_utility.run"]
