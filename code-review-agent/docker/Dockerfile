FROM python:3.11-slim
WORKDIR /app
RUN pip install --no-cache-dir \
    anthropic==0.18.0 \
    fastapi==0.109.0 \
    uvicorn[standard]==0.27.0 \
    pydantic==2.5.3 \
    requests==2.31.0 \
    python-dotenv==1.0.0 \
    PyGithub==2.1.1
ENV PYTHONPATH=/app
ENV PYTHONUNBUFFERED=1
EXPOSE 8000
