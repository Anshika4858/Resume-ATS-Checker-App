## FastAPI ATS Resume Checker API

This project exposes your existing ATS scoring logic from `utils.py` via a FastAPI REST API.

### Setup

```bash
python -m pip install -r requirements.txt
```

### Run

```bash
uvicorn app:app --host 0.0.0.0 --port 8000
```

The server runs on `http://localhost:8000`.

### Production

For deployment (no debug/reload), use Gunicorn:

```bash
gunicorn -k uvicorn.workers.UvicornWorker app:app --bind 0.0.0.0:$PORT --workers 2 --timeout 120
```

### Docs

- Swagger UI: `GET /docs`
- OpenAPI JSON: `GET /openapi.json`

### Endpoint

#### `POST /api/score`

**Request JSON**

```json
{
  "resume": "paste resume text here",
  "job_description": "paste job description here"
}
```

**Response JSON**

```json
{
  "score": 74.32,
  "missing_keywords": ["docker", "kubernetes"],
  "suggestions": [
    "Add the missing keywords naturally in your summary, skills section, and relevant project/experience bullets."
  ]
}
```

### Health check

`GET /health` returns `{"status":"ok"}`.

