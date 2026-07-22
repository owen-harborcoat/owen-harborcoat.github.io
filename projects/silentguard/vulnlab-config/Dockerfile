FROM python:3.11-slim

LABEL maintainer="SilentGuard Team"
LABEL description="SilentGuard VulnLab — Intentionally vulnerable OpenClaw instance"

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends \
    git \
    && rm -rf /var/lib/apt/lists/*

RUN pip install --no-cache-dir websockets

# Copy vulnerable config
COPY . /app/config/
COPY docker-setup.sh /app/docker-setup.sh
RUN chmod +x /app/docker-setup.sh

EXPOSE 18789

CMD ["./docker-setup.sh", "--vulnerable-mode"]
