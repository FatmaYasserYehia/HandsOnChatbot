FROM python:3.12-slim
RUN apt-get update && apt-get install -y build-essential cmake wget
WORKDIR /app
RUN pip install torch --index-url https://download.pytorch.org/whl/cpu
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
ENV PYTHONPATH=/app