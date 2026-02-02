FROM python:3.11-slim

WORKDIR /app
RUN pip install --no-cache-dir aiohttp

COPY . .

CMD ["python", "-u", "app.py"]