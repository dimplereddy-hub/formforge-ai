# FormForge AI - Backend

AI-powered form extraction using OCR and local LLM (Ollama) for offline-first processing.

## Features

- **OCR Extraction**: PaddleOCR for extracting text from images and PDFs
- **AI Processing**: Ollama integration for structured data extraction
- **Offline-First**: No cloud dependencies, all processing local
- **SQLite Database**: Persistent storage of extracted data
- **RESTful API**: FastAPI with complete CRUD operations
- **Data Export**: Export records as JSON, CSV, or JSONL
- **Production-Ready**: Type hints, logging, error handling

## Requirements

- Python 3.11+
- Ollama (with models downloaded)
- PaddleOCR dependencies

## Installation

### 1. Clone and Setup

```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure Environment

Copy `.env.example` to `.env` and customize:

```bash
cp .env.example .env
```

Edit `.env` to set:

- `OLLAMA_BASE_URL`: Ollama server URL (default: http://localhost:11434)
- `OLLAMA_MODEL`: LLM model (default: phi3:mini)
- `DATABASE_URL`: SQLite database path
- `CORS_ORIGINS`: Frontend URLs

### 4. Ensure Ollama is Running

```bash
# Download model (first time only)
ollama pull phi3:mini

# Start Ollama server
ollama serve
```

(Ollama typically runs on http://localhost:11434 by default)

### 5. Run Backend

```bash
python -m uvicorn app.main:app --reload
```

Access at: http://localhost:8000

## API Endpoints

### Upload

```
POST /api/upload
- Upload image or PDF
- Parameters: file (multipart)
- Returns: filename, filepath, size
```

### Extract

```
POST /api/extract
- Extract text and structured data
- Parameters: filename, custom_prompt (optional)
- Returns: extracted JSON, raw text
```

### Records

```
GET /api/records
- Get all records with pagination
- Parameters: skip, limit
- Returns: list of records

GET /api/record/{id}
- Get single record
- Returns: record details

DELETE /api/record/{id}
- Delete record
- Returns: confirmation
```

### Export

```
GET /api/export/json
- Export all records as JSON

GET /api/export/csv
- Export all records as CSV

POST /api/batch-export
- Export to multiple formats
- Parameters: formats (json, csv, jsonl)
```

### Health

```
GET /health
- Health check of services

GET /ready
- Readiness check
```

## Project Structure

```
backend/
├── app/
│   ├── main.py              # FastAPI app
│   ├── config.py            # Configuration from .env
│   ├── database.py          # SQLAlchemy setup
│   ├── utils.py             # Utility functions
│   │
│   ├── api/
│   │   └── routes.py        # API endpoints
│   │
│   ├── services/
│   │   ├── ocr.py           # PaddleOCR service
│   │   ├── ai.py            # Ollama LLM service
│   │   ├── parser.py        # JSON validation and parsing
│   │   └── export.py        # Export to JSON/CSV/JSONL
│   │
│   ├── models/
│   │   └── form.py          # SQLAlchemy Form model
│   │
│   └── schemas/
│       └── form_schema.py   # Pydantic request/response models
│
├── uploads/                 # Uploaded files
├── output/                  # Extracted JSON files
├── database/                # SQLite database
├── .env                     # Environment variables
├── .env.example             # Environment template
├── .gitignore               # Git ignore rules
├── requirements.txt         # Python dependencies
└── README.md                # This file
```

## Configuration

### Environment Variables

```
# Server
HOST=0.0.0.0
PORT=8000
DEBUG=False

# CORS
CORS_ORIGINS=http://localhost:3000,http://localhost:5173

# Database
DATABASE_URL=sqlite:///./database/forms.db

# Folders
UPLOAD_FOLDER=uploads
OUTPUT_FOLDER=output

# OCR
OCR_LANGUAGES=en
OCR_USE_ANGLE_CLS=True

# Ollama/AI
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=phi3:mini
OLLAMA_TIMEOUT=120

# Logging
LOG_LEVEL=INFO
```

## Database Schema

### forms table

| Column     | Type     | Description               |
| ---------- | -------- | ------------------------- |
| id         | INTEGER  | Primary key               |
| filename   | STRING   | Original filename         |
| raw_text   | TEXT     | OCR extracted text        |
| json_data  | JSON     | Structured extracted data |
| created_at | DATETIME | Creation timestamp        |

## Services

### OCRService

- Extract text from images and PDFs
- Support for JPG, PNG, JPEG, PDF, BMP, TIFF
- Confidence scores for each word
- Line-by-line extraction

### AIService

- Send text to Ollama
- Extract structured JSON
- Robust error handling
- Connection retry logic

### ParserService

- Validate JSON responses
- Fix common JSON errors
- Sanitize data
- Support for schema validation

### ExportService

- Export to JSON
- Export to CSV
- Export to JSONL
- Batch export to multiple formats

## Usage Examples

### Python Client Example

```python
import requests
import json

# Upload
with open("form.jpg", "rb") as f:
    files = {"file": f}
    response = requests.post("http://localhost:8000/api/upload", files=files)
    filename = response.json()["filename"]

# Extract
extract_data = {
    "filename": filename,
    "custom_prompt": "Extract name, email, and phone from the form"
}
response = requests.post("http://localhost:8000/api/extract", json=extract_data)
result = response.json()

print(f"Raw text: {result['raw_text']}")
print(f"Extracted data: {result['json_data']}")

# Get records
response = requests.get("http://localhost:8000/api/records")
records = response.json()["records"]

# Export
response = requests.get("http://localhost:8000/api/export/json")
export_result = response.json()
```

### cURL Examples

```bash
# Upload
curl -X POST http://localhost:8000/api/upload \
  -F "file=@form.jpg"

# Extract
curl -X POST http://localhost:8000/api/extract \
  -H "Content-Type: application/json" \
  -d '{
    "filename": "form_20240101_120000_abc12345.jpg",
    "custom_prompt": "Extract structured data from this form"
  }'

# Get all records
curl http://localhost:8000/api/records

# Get single record
curl http://localhost:8000/api/record/1

# Export as CSV
curl http://localhost:8000/api/export/csv > export.csv

# Health check
curl http://localhost:8000/health
```

## Troubleshooting

### Ollama Connection Error

```
Error: Cannot connect to Ollama server
```

**Solution**: Ensure Ollama is running on the configured URL

```bash
ollama serve
```

### No Text Detected

```
Error: No text detected in image
```

**Solution**: Upload a clearer image with better resolution and contrast

### Model Not Found

```
Error: Model 'phi3:mini' not found
```

**Solution**: Download the model first

```bash
ollama pull phi3:mini
```

### Database Lock Error

```
Error: database is locked
```

**Solution**: SQLite doesn't support concurrent writes. Restart the app or adjust pooling.

## Performance Tips

1. **OCR**: PaddleOCR is GPU-enabled but runs on CPU. For better performance, set up GPU drivers.

2. **LLM**: Smaller models (phi3:mini, mistral) are faster. Larger models are more accurate.

3. **Concurrent Requests**: Use a production ASGI server for multiple workers:

   ```bash
   gunicorn app.main:app -w 4 -k uvicorn.workers.UvicornWorker
   ```

4. **Database**: Consider PostgreSQL for production workloads.

## Code Quality

- ✅ Type hints throughout
- ✅ Comprehensive logging
- ✅ Error handling
- ✅ Modular architecture
- ✅ No hardcoded values
- ✅ Production-ready
- ✅ CPU-only compatible

## Development

### Running Tests

```bash
pytest tests/
```

### Type Checking

```bash
mypy app/
```

### Code Formatting

```bash
black app/
```

### Linting

```bash
pylint app/
```

## Deployment

### Using Docker

```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app/ app/
COPY .env .

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

Build and run:

```bash
docker build -t formforge-ai-backend .
docker run -p 8000:8000 -v $(pwd)/database:/app/database formforge-ai-backend
```

## License

MIT License

## Support

For issues and questions, please refer to the main FormForge AI documentation.
