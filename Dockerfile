FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app

# Runtime dependencies only (tests and the deck generator need requirements-dev.txt).
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app/ app/
COPY web/ web/
COPY seed/ seed/

# Run as an ordinary user. The SQLite file lives on /data so it survives restarts.
RUN useradd --create-home --uid 10001 maalcheck && mkdir -p /data && chown maalcheck /data
USER maalcheck
ENV MAALCHECK_DB=/data/maalcheck.db
VOLUME /data

EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=3s --start-period=10s \
  CMD python -c "import sys,urllib.request as u; sys.exit(0 if u.urlopen('http://127.0.0.1:8000/api/health', timeout=2).status == 200 else 1)"

# No secret keys needed. Set MAALCHECK_PIN to protect a public deployment.
# Hosts such as Render pass the port in $PORT.
CMD ["sh", "-c", "exec uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000}"]
