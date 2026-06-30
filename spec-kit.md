# FormForge AI - Project Specification

## Project Title

FormForge AI

---

## Objective

Develop an offline-first AI application that converts handwritten and printed forms into structured digital data using CPU-only inference.

---

## Target Users

- Hospitals
- Educational Institutions
- Government Offices
- Banks
- Small Businesses

---

## Problem Statement

Manual data entry from paper forms is time-consuming and prone to errors. Organizations need an automated solution that works even without internet connectivity.

---

## Proposed Solution

FormForge AI extracts structured information from scanned forms using OCR and local AI models, stores the extracted data locally, and optionally synchronizes records when internet access is available.

---

## Functional Requirements

- Upload image or PDF
- OCR text extraction
- Automatic field identification
- Generate structured JSON
- Store extracted records
- Search saved records
- Export JSON and CSV
- Online synchronization

---

## Non-Functional Requirements

- Offline-first
- CPU-only inference
- Fast response time
- Secure local storage
- Cross-platform compatibility
- Responsive user interface

---

## Input

- JPG
- PNG
- PDF

---

## Output

Structured JSON containing extracted form fields.

Example:

```json
{
  "name": "John Doe",
  "phone": "9876543210",
  "address": "Hyderabad",
  "date": "2026-07-01"
}
```

---

## AI Components

- PaddleOCR
- Ollama
- Phi-3 Mini
- llama.cpp

---

## Database

SQLite for offline storage.

Optional PostgreSQL/Supabase for online synchronization.

---

## System Workflow

Upload Document

↓

OCR

↓

Field Extraction

↓

Local AI Processing

↓

Structured JSON

↓

Local Database

↓

Export / Search / Sync

---

## Future Scope

- Multi-language support
- Signature detection
- QR code extraction
- Batch uploads
- Mobile application
