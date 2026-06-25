FROM python:3.10-slim

WORKDIR /app

# Install system utilities (like gcc for compiling libraries if needed)
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

# Copy backend requirements and install
COPY backend/requirements.txt ./requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

# Copy AI engine requirements and install
COPY ai_engine/requirements.txt ./ai_engine-requirements.txt
RUN pip install --no-cache-dir -r ai_engine-requirements.txt

# Copy backend and AI engine codebases
COPY backend/app ./backend/app
COPY ai_engine/app ./ai_engine/app

# Set python path so backend/app can import from ai_engine/app
ENV PYTHONPATH=/app

EXPOSE 8000

CMD ["uvicorn", "backend.app.main:app", "--host", "0.0.0.0", "--port", "8000"]
