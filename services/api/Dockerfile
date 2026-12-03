# syntax=docker/dockerfile:1

# ---- Build/runtime image for the Chokhix API ----
FROM python:3.12-slim AS runtime

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PYTHONPATH=/app

WORKDIR /app

# The hatchling build needs the package and the readme, so copy them before
# installing. (Dependency caching still holds unless these files change.)
COPY pyproject.toml README.md ./
COPY app ./app
RUN pip install --upgrade pip && pip install .

# Alembic migrations + config (applied on startup when a database is set).
COPY alembic.ini ./
COPY migrations ./migrations

# Run as a non-root user.
RUN useradd --no-create-home --uid 10001 chokhix
USER 10001

EXPOSE 8080

# Bind to all interfaces inside the container; front with a proxy/ingress.
ENV CHOKHIX_HOST=0.0.0.0 \
    CHOKHIX_PORT=8080

HEALTHCHECK --interval=15s --timeout=5s --retries=5 --start-period=10s \
    CMD python -c "import urllib.request,sys; sys.exit(0 if urllib.request.urlopen('http://127.0.0.1:8080/health/ready').status==200 else 1)"

# `python -m` keeps /app (with the migrations) first on the import path.
CMD ["python", "-m", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8080"]
