FROM python:3.11-slim

WORKDIR /app

RUN pip install --no-cache-dir numpy pillow

COPY worker.py .
COPY merge.py .

ENV PYTHONUNBUFFERED=1

CMD ["python", "worker.py"]