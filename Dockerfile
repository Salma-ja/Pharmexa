# Pharmexa Dockerfile
# Base image: official lightweight Python 3.12 image
FROM python:3.12-slim

# Prevent Python from writing .pyc files and ensure logs flush immediately
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PORT=8000

# Working directory inside the container
WORKDIR /app

# Copy and install Python dependencies first (improves Docker layer caching)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code and sample dataset
COPY app ./app
COPY data ./data

# Create a non-root user to run the app safely
RUN adduser --disabled-password --gecos "" appuser && chown -R appuser:appuser /app
USER appuser

# Document the port the FastAPI server listens on
EXPOSE 8000

# Container healthcheck hitting the /health endpoint
HEALTHCHECK --interval=30s --timeout=5s --start-period=5s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health', timeout=3)" || exit 1

# Start FastAPI with Uvicorn
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
