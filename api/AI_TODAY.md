## Context
QMS backend built with FastAPI + PostgreSQL + SQLAlchemy + Alembic.
Single-tenant DB per customer.
Paper-first QMS with AI assist (no auto-approval).
Repo root package: `api/`.

## What is working
- FastAPI app running (`/health` OK).
- PostgreSQL via Docker; DB connection stable.
- Alembic migrations working.
- `orgs` table exists.
- `evidence_files` implemented (upload, list, download).
- Local filesystem storage working.
- SOP upload implemented and working.
- `sops` table linked to `evidence_files` via FK.

## Current blocker
None.

## What I tried
- Uploaded SOP PDF via `/sops/upload`.
- Verified SOP record created.
- Verified linked `evidence_files` record.
- Downloaded SOP via SOP endpoint successfully.

## Next step to do tomorrow
- Implement SOP ingestion layer:
  - Tables: `sop_ingestions`, `sop_steps`, `sop_rules`
  - Endpoint: `POST /sops/{sop_id}/ingest`
  - Store raw extraction JSONB + minimal normalized placeholders


codex resume 019bbf5c-3345-7650-baf6-09fe6f703ba1