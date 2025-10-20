FROM ghcr.io/astral-sh/uv:python3.12-alpine

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV PYTHONPATH=/app

RUN apk add --no-cache \
    bash \
    build-base \
    libffi-dev \
    openssl-dev \
    ca-certificates

# RUN adduser -D appuser
# USER appuser
# WORKDIR /app

RUN echo "requests==2.32.5" > requirements.txt && \
    uv venv venv && \
    . venv/bin/activate && \
    uv pip install -r requirements.txt

# COPY --chown=appuser:appuser . /app/

# CMD ["venv/bin/python", "-m", "src.main"]
