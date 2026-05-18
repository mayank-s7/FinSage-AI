FROM python:3.11-slim
WORKDIR /app
COPY apps/api/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY apps/api/src ./src
COPY data/policies ./data/policies
COPY scripts ./scripts
ENV PYTHONPATH=/app/src
ENV DATABASE_URL=sqlite+aiosqlite:///./data/finsage.db
EXPOSE 8000
CMD ["uvicorn", "finsage.main:app", "--host", "0.0.0.0", "--port", "8000"]
