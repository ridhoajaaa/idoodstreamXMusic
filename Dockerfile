FROM python:3.12-slim

# Install system dependencies + Build tools + Node.js (JS Runtime wajib buat YouTube 2026)
RUN apt-get update && \
    apt-get install -y --no-install-recommends \
    git ffmpeg curl unzip build-essential python3-dev nodejs npm && \
    rm -rf /var/lib/apt/lists/*

# Paksa Python buat langsung keluarin Log
ENV PYTHONUNBUFFERED=1

WORKDIR /app

# Upgrade pip
RUN pip install --no-cache-dir -U pip

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["python3", "main.py"]