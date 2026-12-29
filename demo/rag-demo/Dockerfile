FROM python:3.12-slim

WORKDIR /app

# Install only the dependencies needed for the Streamlit demo (skipping PyTorch / sentence-transformers)
RUN pip install --no-cache-dir \
    "streamlit>=1.68.0,<2.0.0" \
    "requests>=2.34.0,<3.0.0"

COPY data ./data
COPY setup_db.py db_helper.py app.py ./

# Pre-build the SQLite demo database during image build
RUN python setup_db.py

ENV PHARMEXA_DB_BACKEND=sqlite
ENV OLLAMA_URL=http://host.docker.internal:11434/api/chat

EXPOSE 8501

CMD ["streamlit", "run", "app.py", "--server.port=8501", "--server.address=0.0.0.0", "--server.headless=true"]
