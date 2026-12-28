FROM python:3.14.4-slim-trixie
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY services services
COPY migrations migrations
# INTENTIONALLY VULNERABLE: runs as root (UID 0), no non-root user
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
