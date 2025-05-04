FROM python:3.9-slim
WORKDIR /app
COPY requirements.txt requirements.txt
RUN pip install --no-cache-dir -r requirements.txt \
    && pip install opentelemetry-distro
COPY . .
COPY .env .env
CMD ["opentelemetry-instrument", "python", "generate_traffic.py"]