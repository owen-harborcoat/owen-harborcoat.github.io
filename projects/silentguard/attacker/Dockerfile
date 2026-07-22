FROM python:3.11-slim

LABEL maintainer="SilentGuard Team"
LABEL description="SilentGuard Attacker — White-hat red-team tools"

WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy attacker modules
COPY . .

# Ethical banner on startup
CMD ["python", "-u", "main.py"]
