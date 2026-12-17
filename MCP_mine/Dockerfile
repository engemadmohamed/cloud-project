# Stage 1: install dependencies into a virtualenv (build tools stay in this stage)
FROM python:3.12-slim AS builder
WORKDIR /build
RUN python -m venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"
# requirements are copied first so Docker caches this layer when only code changes
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Stage 2: small runtime image, runs as a normal (non-root) user
FROM python:3.12-slim
RUN useradd --create-home --uid 1000 appuser \
 && mkdir -p /app/uploads && chown appuser:appuser /app/uploads
COPY --from=builder /opt/venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH" PYTHONUNBUFFERED=1
WORKDIR /app
COPY --chown=appuser:appuser app/ .
USER appuser
EXPOSE 8000
HEALTHCHECK --interval=15s --timeout=3s --start-period=20s --retries=3 \
  CMD python -c "import urllib.request,sys; sys.exit(0 if urllib.request.urlopen('http://127.0.0.1:8000/health', timeout=2).status == 200 else 1)"
# --preload: the database is initialised once, not once per worker
CMD ["gunicorn", "--preload", "--workers", "2", "--threads", "4", "--timeout", "180", "--bind", "0.0.0.0:8000", "--access-logfile", "-", "app:app"]
