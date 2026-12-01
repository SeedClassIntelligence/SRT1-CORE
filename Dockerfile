FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PORT=7486 \
    SRT1_REPO_PATH=/app \
    SRT1_DATA_DIR=/app/.srt1 \
    SRT1_CLOUD_DB=/app/.srt1/srt1_cloud.db \
    SRT1_ENTITLEMENTS_DB=/app/.srt1/entitlements.db \
    SRT1_NO_BROWSER=1

WORKDIR /app
COPY . /app
RUN python -m pip install --no-cache-dir . \
    && mkdir -p /app/.srt1 \
    && useradd --create-home --uid 10001 srt1 \
    && chown -R srt1:srt1 /app

USER srt1
EXPOSE 7486

HEALTHCHECK --interval=30s --timeout=5s --start-period=90s --retries=3 \
  CMD python -c "import os,urllib.request; urllib.request.urlopen('http://127.0.0.1:'+os.environ.get('PORT','7486')+'/ready',timeout=4)"

CMD ["sh", "-c", "python scripts/deployment_preflight.py && exec python -m srt1_code_indexer.engine --repo_path \"$SRT1_REPO_PATH\" --port \"$PORT\""]
