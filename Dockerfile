FROM python:3.12-slim
WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
EXPOSE 8000
CMD ["sh", "-c", "if [ -n \"$RAILWAY_ENVIRONMENT\" ]; then timeout 120 python -m scripts.sync_images --apply || echo 'Image sync incomplete' >&2; fi; exec uvicorn app.main:app --host 0.0.0.0 --port 8000"]
