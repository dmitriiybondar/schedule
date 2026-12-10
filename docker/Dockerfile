FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    TZ=Europe/Kyiv

RUN apt-get update && \
    apt-get install -y --no-install-recommends tzdata && \
    rm -rf /var/lib/apt/lists/*

RUN useradd --no-create-home botuser

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY --chown=botuser:botuser src ./src
COPY --chown=botuser:botuser alembic.ini ./
COPY --chown=botuser:botuser migrations ./migrations

RUN mkdir -p /app/frontend/img/avatars && chown -R botuser:botuser /app/frontend

USER botuser

CMD ["python", "-m", "src.bot"]
