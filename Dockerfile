FROM python:3.11-slim

RUN apt-get update \
    && apt-get install -y --no-install-recommends libgl1 libglib2.0-0 libxcb1 \
    && rm -rf /var/lib/apt/lists/* \
    && useradd -m -u 1000 app

WORKDIR /app

# CPU-only PyTorch keeps the image much smaller
RUN pip install --no-cache-dir torch torchvision --index-url https://download.pytorch.org/whl/cpu
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY --chown=app app ./app
COPY --chown=app models ./models
RUN chown app /app
USER app

ENV YOLO_CONFIG_DIR=/tmp \
    OMP_NUM_THREADS=2 \
    PORT=7860 \
    WEAPON_DETECT_ENABLE_LIVE_MONITORING=false \
    WEAPON_DETECT_ENABLE_GALLERY=false \
    WEAPON_DETECT_MAX_UPLOAD_MB=50

EXPOSE 7860
CMD ["sh", "-c", "exec uvicorn app.main:app --host 0.0.0.0 --port $PORT --proxy-headers --forwarded-allow-ips='*'"]
