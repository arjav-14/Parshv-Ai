# ==============================================================================
# Parshv AI — Enterprise 24 kHz Neural Voice Intelligence Platform
# Production NVIDIA CUDA Container for AWS / GCP / Azure GPU Instances
# ==============================================================================
FROM nvidia/cuda:12.1.0-runtime-ubuntu22.04

ENV DEBIAN_FRONTEND=noninteractive
ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1

# Install system dependencies (espeak-ng, audio codecs, python3)
RUN apt-get update && apt-get install -y --no-install-recommends \
    python3 \
    python3-pip \
    python3-dev \
    espeak-ng \
    libsndfile1 \
    ffmpeg \
    git \
    curl \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Upgrade pip & install torch with CUDA 12.1 support
RUN pip3 install --no-cache-dir --upgrade pip && \
    pip3 install --no-cache-dir torch torchaudio --index-url https://download.pytorch.org/whl/cu121

# Install platform requirements
COPY requirements.txt .
RUN pip3 install --no-cache-dir -r requirements.txt && \
    pip3 install --no-cache-dir indic-transliteration websockets uvicorn

# Copy application files, models, and compiled frontend assets
COPY . .

# Expose production port
EXPOSE 8000

# Healthcheck
HEALTHCHECK --interval=30s --timeout=10s --start-period=30s --retries=3 \
  CMD curl -f http://localhost:${PORT:-8000}/v1/health || exit 1

# Launch High-Concurrency FastAPI Gateway (dynamically binds to Render's $PORT)
CMD ["sh", "-c", "uvicorn api_server:app --host 0.0.0.0 --port ${PORT:-8000} --workers 1 --ws auto"]
