FROM python:3.12-slim

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends \
    libgl1 \
    libglib2.0-0 \
    curl \
    nodejs \
    npm \
    && rm -rf /var/lib/apt/lists/*

COPY backend/requirements.txt ./requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

COPY backend/ ./backend/
COPY prisma/ ./prisma/

RUN mkdir -p backend/uploads backend/models backend/tensorboard

ENV PYTHONPATH=/app/backend
ENV PYTHONUNBUFFERED=1
ENV DATABASE_URL=postgresql://pikon:pikon_secret@postgres:5432/pikon_db

WORKDIR /app/backend

EXPOSE 8000

CMD ["sh", "-c", "cd /app/prisma && npx prisma migrate deploy && cd /app/backend && prisma generate --schema=/app/prisma/schema.prisma && uvicorn app.main:app --host 0.0.0.0 --port 8000"]
