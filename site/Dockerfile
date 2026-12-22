FROM python:3.12-slim

WORKDIR /app
COPY . .

ENV HOST=0.0.0.0 \
    PORT=8766 \
    DATA_DIR=/data

VOLUME ["/data"]
EXPOSE 8766

CMD ["python", "app.py"]
