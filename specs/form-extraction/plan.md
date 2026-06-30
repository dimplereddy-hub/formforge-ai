# Implementation Plan: Form Extraction

## Summary

The frontend upload flow calls the extraction service, displays OCR text and structured fields, and stores the latest result for review.

## Technical Context

- Frontend: React upload, preview, results, and history views
- Backend: FastAPI routes with OCR, AI parsing, and export services
- Storage: SQLite-backed records for offline use
- Quality: Jest coverage for API behavior plus CI lint, format, type, audit, and secret checks

## Implementation Steps

- Keep upload and extraction API helpers isolated in `src/services/api.js`.
- Route successful extraction results into the Results view.
- Persist processed records through backend storage services.
- Keep export behavior separate from extraction logic.

## Validation

- `npm run lint`
- `npm run format:check`
- `npm run type_check`
- `npm run test`
- `npm run coverage`
- `npm run audit`
