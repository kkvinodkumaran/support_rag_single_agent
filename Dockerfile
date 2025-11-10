# ───────────────────────────────────────────
#  Dockerfile — Support RAG Single Agent
# ───────────────────────────────────────────
FROM python:3.11-slim

WORKDIR /app

# System deps (optional build tools for some wheels)
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Install uv
RUN pip install --no-cache-dir uv

# Copy project files
COPY pyproject.toml README.md app_streamlit.py rag_utils.py .env.example ./

# Create virtual env & install deps
RUN uv sync

# Expose Streamlit port
EXPOSE 8501

# Run the app
CMD ["uv", "run", "streamlit", "run", "app_streamlit.py", "--server.address=0.0.0.0", "--server.port=8501"]
