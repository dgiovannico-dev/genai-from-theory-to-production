FROM python:3.12-slim-bookworm

WORKDIR /app

# Install the course collections-manager (path dependency from week2/)
COPY collections-manager /tmp/collections-manager
RUN pip install --no-cache-dir /tmp/collections-manager

COPY easy-rag/backend/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY easy-rag/backend/app ./app

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
