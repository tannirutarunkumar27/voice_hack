FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app/ app/
COPY web/ web/
COPY seed/ seed/

# SQLite DB lives on a volume so data survives restarts; seeded on first run.
ENV MAALCHECK_DB=/data/maalcheck.db
VOLUME /data

EXPOSE 8000
# No secret keys required. Speech recognition runs in the browser.
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
