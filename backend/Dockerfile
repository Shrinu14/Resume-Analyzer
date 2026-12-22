###############################
#   Fitmark backend           #
#   Dockerfile                #
###############################

FROM python:3.11-slim

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1 \
    PYTHONPATH=/app

WORKDIR /app

# OS packages: Java for LanguageTool, Tesseract for OCR, Poppler for PDF tools
RUN apt-get update \
 && apt-get install -y --no-install-recommends \
      default-jre-headless \
      tesseract-ocr \
      poppler-utils \
      libgl1 \
      build-essential \
      curl \
 && rm -rf /var/lib/apt/lists/*

# Python dependencies first, so code changes do not reinstall everything
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt \
 && python -m spacy download en_core_web_sm

# Application code
COPY . .

# Render sets PORT; 8001 is used locally
ENV PORT=8001
EXPOSE 8001

CMD ["sh", "-c", "uvicorn src.app.api:app --host 0.0.0.0 --port ${PORT}"]
