# EIT Assistant – production image
FROM python:3.12-slim

WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Application code
COPY app/ ./app/

# Run on port 8080 (per requirements)
ENV PYTHONUNBUFFERED=1
EXPOSE 8080

# GEMINI_API_KEY must be set at runtime
CMD ["python", "-m", "app"]
