# syntax=docker/dockerfile:1
# Start from the repository folder:  docker compose up -d --build
FROM python:3.12-alpine

# ffmpeg: full decode check for all formats (without ffmpeg only the MP3 frame structure is checked)
RUN apk add --no-cache ffmpeg tzdata

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app/ /app/
# readable for any user the container runs as (a Git checkout may carry restrictive permissions)
RUN chmod -R a+rX /app

ENV DATA_DIR=/data \
    PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    TZ=Europe/Berlin

EXPOSE 8080
VOLUME ["/data"]
HEALTHCHECK --interval=60s --timeout=5s CMD wget -qO- http://127.0.0.1:8080/healthz >/dev/null || exit 1
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8080", "--workers", "1", "--no-access-log", "--timeout-graceful-shutdown", "10"]
