FROM python:3.13-slim

WORKDIR /app

# Install system dependencies for PostgreSQL driver and general compilation
RUN apt-get update \
    && apt-get install -y --no-install-recommends gcc libpq-dev \
    && rm -rf /var/lib/apt/lists/*

# Install python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Run the start script to launch both Celery and FastAPI
RUN chmod +x start.sh
CMD ["./start.sh"]
