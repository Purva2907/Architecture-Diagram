FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PORT=8765 \
    ARCHLENS_HOST=0.0.0.0 \
    ARCHLENS_DATA_DIR=/data

WORKDIR /app

COPY ai_providers.py parsers.py prompts.py report_builder.py sample_data.py server.py ./
COPY static/ ./static/

RUN mkdir -p /data && useradd --create-home --shell /bin/sh archlens && chown -R archlens:archlens /app /data
USER archlens

EXPOSE 8765

HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
  CMD python -c "import os, urllib.request; urllib.request.urlopen(f'http://127.0.0.1:{os.environ.get(\"PORT\", \"8765\")}/api/health', timeout=4)" || exit 1

CMD ["python", "server.py"]

