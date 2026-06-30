# User Manual

## Overview

FormForge AI converts scanned forms, images, and PDFs into structured digital data using OCR and local AI.

## Getting Started

1. Install dependencies:
   - `npm install`
   - `cd backend && python -m pip install -r requirements.txt`
2. Copy `.env.example` to `.env` and configure.
3. Start backend: `cd backend && python -m uvicorn app.main:app --reload`
4. Start frontend: `npm run dev`

## Uploading Documents

- Use the upload form to submit a scanned image or PDF.
- Supported formats: JPG, PNG, PDF.
- The backend saves uploads in `backend/uploads`.

## Extracting Data

- After upload, the backend performs OCR and local AI extraction.
- Extracted fields are saved to the database and shown in the UI.

## Exporting Data

- Export records as CSV or JSON from the backend API.
- Use the export endpoints under `/api/export`.

## Troubleshooting

- Ensure Ollama is running and the selected model is available.
- Confirm `DATABASE_URL` points to a writable SQLite file.
- Check logs in `backend/logs` for errors.
