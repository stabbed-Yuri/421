FROM python:3.12-slim AS base

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

RUN pip install --no-cache-dir uv
WORKDIR /app

COPY pyproject.toml uv.lock* ./
COPY packages ./packages
COPY services ./services

RUN useradd --create-home --uid 10001 appuser
RUN uv sync --frozen --no-dev

FROM python:3.12-slim AS runtime

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

RUN useradd --create-home --uid 10001 appuser
WORKDIR /app

COPY --from=base /app /app
ENV PATH="/app/.venv/bin:${PATH}"

USER appuser
EXPOSE 8000

CMD ["sh", "-c", "alembic upgrade head && uvicorn booking_app.main:app --host 0.0.0.0 --port 8000"]