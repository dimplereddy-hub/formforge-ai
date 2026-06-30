# FormForge AI Constitution

## Principles

- Keep form extraction workflows offline-first and privacy-preserving.
- Prefer clear, testable specifications before implementation.
- Preserve AGPLv3 license compliance for all distributed changes.
- Treat OCR, AI parsing, export, and storage as separate service boundaries.

## Tech Stack

- Frontend: React, Vite, Tailwind CSS
- Backend: FastAPI, SQLite, OCR and AI service modules
- Quality: ESLint, Prettier, Biome, Oxlint, Knip, Jest, TypeScript checks
- Security: Gitleaks, detect-secrets, npm audit

## Development Guidelines

- New features must include a spec under `specs/<feature>/`.
- Each feature spec should include `spec.md`, `plan.md`, and `tasks.md`.
- CI must run linting, formatting, type checking, tests, coverage, audit, and secret scanning.
- Documentation must be updated when user workflows or setup steps change.
