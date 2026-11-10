# Multi-Stage Production Dockerfile pour AgentTube Studio
FROM python:3.11-slim AS builder
WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

FROM python:3.11-slim AS runner
WORKDIR /app
COPY . .
EXPOSE 8081
CMD ["python", "server.py"]
