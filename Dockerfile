# ---- Stage 1: Build ----
FROM python:3.12-slim AS builder
WORKDIR /app
COPY requirements.txt .
RUN python -m venv /opt/venv && /opt/venv/bin/pip install --no-cache-dir -r requirements.txt

# ---- Stage 2: Production ----
FROM python:3.12-slim
WORKDIR /app
ENV PATH=/opt/venv/bin:$PATH \
    PYTHONUNBUFFERED=1 \
    APP_ENV=production \
    PEDISAFE_DB_PATH=/data/pedisafe.db

COPY --from=builder /opt/venv /opt/venv
COPY . .

# /data = nơi gắn volume (Railway). Tách khỏi /app/data (chứa bảng WHO/lịch tiêm trong image).
# Chạy root trong container để ghi được vào volume (volume Railway mount owned-by-root).
RUN mkdir -p /data

EXPOSE 8000

# Railway/Render cấp $PORT; mặc định 8000 khi chạy local.
CMD ["sh", "-c", "uvicorn src.main:app --host 0.0.0.0 --port ${PORT:-8000} --proxy-headers --forwarded-allow-ips='*'"]
