FROM python:3.12-alpine

WORKDIR /app

COPY main.py ./main.py

RUN addgroup -S app && adduser -S app -G app
USER app

ENV PORT=8000
EXPOSE 8000

HEALTHCHECK --interval=10s --timeout=3s --retries=5 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health', timeout=2)"

CMD ["python", "main.py"]
