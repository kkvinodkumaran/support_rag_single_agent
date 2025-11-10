FROM python:3.11-slim

WORKDIR /app

# Copy pyproject.toml first for better caching
COPY pyproject.toml ./
RUN pip install --no-cache-dir uv
RUN uv sync

# Copy the rest of the application
COPY . .

EXPOSE 8501

CMD ["uv", "run", "streamlit", "run", "streamlit_app.py", "--server.address=0.0.0.0", "--server.port=8501"]
