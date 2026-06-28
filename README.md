# FormForge AI

## Overview

FormForge AI is an offline-first, CPU-powered AI application that converts handwritten and printed forms into structured digital data. It extracts key information from forms using OCR and local AI models, making data searchable, editable, and exportable.

The application is designed to work completely offline while also supporting online synchronization when internet connectivity is available.

---

## Problem Statement

Many organizations still rely on manual data entry from paper forms. This process is slow, error-prone, and difficult to manage at scale.

FormForge AI automates the extraction of structured information from unstructured documents, reducing manual effort and improving accuracy.

---

## Solution

The application accepts scanned forms, PDFs, or images and automatically extracts important information such as names, addresses, phone numbers, dates, and other form fields into a structured JSON format.

---

## Features

* Offline-first architecture
* CPU-only AI inference
* OCR-based text extraction
* Automatic field detection
* Structured JSON generation
* CSV export
* Local SQLite storage
* Search previous records
* Optional cloud synchronization
* Responsive web interface

---

## AI Pipeline

Image / PDF

↓

OCR (PaddleOCR)

↓

Field Detection

↓

Local LLM (Phi-3 Mini via Ollama)

↓

Structured JSON

↓

SQLite Database

↓

Search / Export / Sync

---

## Technology Stack

### Frontend

* React
* Tailwind CSS

### Backend

* FastAPI

### AI

* PaddleOCR
* Ollama
* Phi-3 Mini
* llama.cpp

### Database

* SQLite (Offline)
* PostgreSQL / Supabase (Online Sync)

---

## Offline Mode

All core functionality works without an internet connection using local AI models running on the CPU.

---

## Online Mode

When internet is available, users can synchronize records, back up data, and access their data across multiple devices.

---

## Future Enhancements

* Multi-language OCR
* QR code extraction
* Digital signatures
* Batch document processing
* Mobile application

---

## License

GNU Affero General Public License v3.0 (AGPL-3.0)
