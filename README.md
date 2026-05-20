# IntelliPDF AI

Production-ready, modular PDF intelligence platform that converts PDFs to editable DOCX with high layout fidelity.

## Features

- Text-based PDF detection and direct conversion
- OCR pipeline with PP-OCRv5 and PP-StructureV3
- Bangla, English, and mixed-language OCR support
- Layout, table, and document structure reconstruction
- FastAPI API with Celery + Redis background processing
- Dockerized deployment

## Quick Start (Local)

1. Create and activate a Python 3.12 environment.
2. Install dependencies:

```
pip install -r requirements.txt
```

3. If you are running outside Docker Compose, start Redis:

```
docker run --rm -p 6379:6379 redis:7
```

4. Run API and worker (in separate terminals):

```
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

```
celery -A app.core.celery_app.celery_app worker --loglevel=INFO
```

5. Upload a PDF:

```
curl -F "file=@sample.pdf" http://localhost:8000/upload
```

## Docker Compose

```
docker compose up --build
```

This starts the API, worker, and Redis together.

## Configuration

See `.env` for available settings.
