# backend/Dockerfile

# 1. Use a small Python image
FROM python:3.11-slim

# 2. Set working directory
WORKDIR /app

# 3. Install system deps (if you later need psycopg2 or similar, keep this)
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# 4. Copy requirements first (for better Docker caching)
COPY requirements.txt .

# 5. Install Python deps
RUN pip install --no-cache-dir -r requirements.txt

# 6. Copy app code
COPY . .

# 7. Expose FastAPI port
EXPOSE 8000

# 8. Start Uvicorn
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
