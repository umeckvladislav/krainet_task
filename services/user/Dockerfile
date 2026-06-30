FROM python:3.12-slim

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV PYTHONPATH=/app

RUN apt-get update && apt-get install -y --no-install-recommends \
    libpq-dev gcc \
    && rm -rf /var/lib/apt/lists/*

COPY requirements-base.txt /app/requirements-base.txt
RUN pip install --no-cache-dir -r requirements-base.txt

COPY shared /app/shared
COPY services/user /app/services/user

WORKDIR /app/services/user

EXPOSE 8001
