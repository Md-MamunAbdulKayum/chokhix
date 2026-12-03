# syntax=docker/dockerfile:1

# ---- Build/runtime image for the Chokhix API ----
FROM python:3.12-slim AS runtime

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /app

# Install dependencies first for better layer caching.
COPY pyproject.toml ./
RUN pip install --upgrade pip && pip install .

# Copy application source.
COPY app ./app

# Run as a non-root user.
RUN useradd --no-create-home --uid 10001 chokhix
USER 10001

EXPOSE 8080

# Bind to all interfaces inside the container; front with a proxy/ingress.
ENV CHOKHIX_HOST=0.0.0.0 \
    CHOKHIX_PORT=8080

HEALTHCHECK --interval=15s --timeout=5s --retries=5 --start-period=10s \
    CMD python -c "import urllib.request,sys; sys.exit(0 if urllib.request.urlopen('http://127.0.0.1:8080/health/ready').status==200 else 1)"

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8080"]
