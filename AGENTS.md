# Agents Documentation

This repository uses agents to coordinate AI workflows, data processing, and automation.

## Agent Roles

- **OCR Agent**: Extracts text from images and PDFs.
- **AI Agent**: Processes extracted text and converts it into structured JSON.
- **Export Agent**: Generates CSV/JSON exports for saved records.

## Usage

Agents are implemented in the backend services under `backend/app/services`.

## Maintenance

- Update prompt logic in `backend/app/services/ai.py`.
- Add new extraction or export capabilities by extending service modules.
