FROM python:3.12-slim

WORKDIR /app
COPY src ./src
COPY pyproject.toml .

ENV PYTHONPATH=/app/src
CMD ["python", "-c", "print('Rastreamento distribuido leve -- importe tracing_lite no seu script.')"]
