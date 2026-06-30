# Feature: Form Extraction

## Goal

Extract structured data from uploaded forms, images, and PDFs.

## Inputs

- JPG, PNG, PDF files
- User-uploaded documents

## Expected Behavior

- Perform OCR on the document.
- Detect and extract named fields.
- Return JSON output with field labels and values.

## Acceptance Criteria

- Uploaded file is accepted by the backend.
- OCR text is extracted successfully.
- Structured JSON is produced and stored in the database.
