# 🚀 Role 10: DevOps Engineer Specification

## 1. DevOps & Operational Strategy
The BIT 01 infrastructure is designed for **single-command containerized deployment**, high reliability, and continuous integration via automated GitHub Actions workflows.

---

## 2. Containerization Architecture (Docker)

### 2.1 Multi-Stage Dockerfile Blueprint
```dockerfile
# Multi-stage lightweight Python runtime
FROM python:3.11-slim AS builder

WORKDIR /app
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    curl \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir --user -r requirements.txt

# Final Runtime Image
FROM python:3.11-slim AS runner

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends \
    adb \
    curl \
    && rm -rf /var/lib/apt/lists/*

COPY --from=builder /root/.local /root/.local
COPY . /app

ENV PATH=/root/.local/bin:$PATH
ENV PYTHONUNBUFFERED=1

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=5s --start-period=5s --retries=3 \
  CMD curl -f http://localhost:8000/ || exit 1

CMD ["python", "run.py"]
```

---

## 3. Orchestration (`docker-compose.yml`)
```yaml
version: "3.8"

services:
  bit01:
    build: .
    container_name: bit01-ai
    restart: unless-stopped
    ports:
      - "8000:8000"
    environment:
      - PORT=8000
      - HOST=0.0.0.0
    env_file:
      - .env
    volumes:
      - ./data:/app/data
      - ./notebooks:/app/notebooks
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8000/"]
      interval: 30s
      timeout: 5s
      retries: 3
```

---

## 4. Continuous Integration Pipeline (GitHub Actions)

A GitHub Actions workflow template (`ci/ci.yml`) is provided for automated testing:
1. **Linting & Code Formatting**: `flake8`, `black --check`.
2. **Security Vulnerability Scanning**: `pip-audit` or `safety`.
3. **Automated Test Execution**: `pytest` execution across supported Python versions (3.9, 3.10, 3.11, 3.12).
4. **Docker Build Verification**: Validates Docker image build without failure.
