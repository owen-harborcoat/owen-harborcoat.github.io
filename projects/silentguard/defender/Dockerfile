FROM python:3.11-slim

LABEL maintainer="SilentGuard Team"
LABEL description="SilentGuard Defender — Memory auditing, skill sandbox, and policy guard"

WORKDIR /app

# Install system dependencies for eBPF monitoring stubs
RUN apt-get update && apt-get install -y --no-install-recommends \
    iproute2 \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["python", "-u", "main.py"]
