FROM python:3.11-slim

WORKDIR /app

# Dependencias del sistema necesarias para numpy/pandas/yfinance
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8000

# Un solo worker para mantener el estado compartido del WebSocket
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
