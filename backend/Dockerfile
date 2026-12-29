###############################
#   Fitmark backend           #
#   Dockerfile                #
###############################
#
# Default build is light enough for free hosting (no torch, spaCy or Java).
# To include the Match score, build with --build-arg INSTALL_MATCH=true on a
# host with at least 2 GB RAM, and set MATCH_ENABLED=true.

FROM python:3.11-slim

ARG INSTALL_MATCH=false

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1 \
    PYTHONPATH=/app

WORKDIR /app

# Tesseract reads text from images (resume and job description uploads)
RUN apt-get update \
 && apt-get install -y --no-install-recommends tesseract-ocr curl \
 && rm -rf /var/lib/apt/lists/*

# Dependencies first, so code changes do not reinstall everything
COPY requirements-free.txt requirements.txt ./
RUN pip install --no-cache-dir -r requirements-free.txt \
 && if [ "$INSTALL_MATCH" = "true" ]; then \
      apt-get update \
      && apt-get install -y --no-install-recommends default-jre-headless \
      && rm -rf /var/lib/apt/lists/* \
      && pip install --no-cache-dir -r requirements.txt \
      && python -m spacy download en_core_web_sm; \
    fi

# Application code
COPY . .

# Render sets PORT; 8001 is used locally
ENV PORT=8001
EXPOSE 8001

CMD ["sh", "-c", "uvicorn src.app.api:app --host 0.0.0.0 --port ${PORT}"]
