# Stage 1: Build and test
FROM python:3.11-slim AS builder

RUN apt-get update && apt-get install -y \
    iputils-ping \
    wget \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY src/ ./src/
COPY tests/ ./tests/

# Run tests during build
RUN cd tests && python -m pytest . -v

# Stage 2: Runtime
FROM python:3.11-slim

RUN apt-get update && apt-get install -y \
    iputils-ping \
    wget \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY --from=builder /app/src ./src
COPY --from=builder /app/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

RUN mkdir -p reports

CMD ["python", "src/main.py", "--cycles", "3", "--interface", "eth0"]
