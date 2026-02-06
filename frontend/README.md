# Pharma QMS Frontend (React + Vite + TypeScript)

This frontend matches the API routes you shared:

- SOPs:
  - `POST /sops/upload` (multipart: file + metadata)
  - `GET /sops` (limit, offset)
  - `GET /sops/{sop_id}`
  - `GET /sops/{sop_id}/download`
  - `POST /sops/{sop_id}/ingest` (no file)
  - `GET /sops/{sop_id}/steps`
  - `GET /sops/{sop_id}/rules`
  - `GET /sops/{sop_id}/ingestions`
- Evidence:
  - `POST /evidence_files` (multipart file)
  - `GET /evidence_files/{evidence_id}`
  - `GET /evidence_files/{evidence_id}/download`
- Users:
  - `POST /users`
  - `GET /users`

---

## Prerequisites

- **Node.js**: `>= 18.18.0` (recommended: Node 20+)
- **npm**: comes with Node (pnpm/yarn also OK, but commands below use npm)
- Backend running (FastAPI) e.g. `http://localhost:8000`

---

## Setup

1) Install dependencies:

```bash
npm install
```

2) Create `.env` in project root:

```bash
# Backend base URL
VITE_API_BASE_URL=http://localhost:8000
```

3) Run the dev server:

```bash
npm run dev
```

Open: http://localhost:5173

---

## Build & Preview

```bash
npm run build
npm run preview
```

---

## What’s included

### Routes
- `/sops` — SOP list
- `/sops/upload` — upload SOP PDF + metadata
- `/sops/:sopId` — SOP detail:
  - Download SOP
  - Trigger ingest
  - Tabs for steps / rules / ingestions
- `/evidence` — upload evidence + download

### Notes
- Draft review + event timeline UI are **not** included because draft/event endpoints were not provided yet.
  Once you share those routes, we can add:
  - `/ingestions/:id` (events timeline)
  - `/drafts/:id` (QA JSON editor)

---

## Troubleshooting

### CORS error
Make sure your FastAPI backend has CORS enabled for `http://localhost:5173`.

### Wrong API base URL
Confirm `VITE_API_BASE_URL` matches your backend host/port.

---

## Folder structure (high level)

```
src/
  api/        # axios client + typed API calls
  app/        # router + app wiring
  components/ # small reusable UI components
  pages/      # route pages
  ui/         # minimal Tailwind UI primitives (Button/Card/Tabs/etc)
```

---

## Updated UI Shell (Master Wireframe Layout)

This project now uses a persistent **Topbar + Sidebar** layout with nested routes.

### New routes added (placeholders for now)
- `/dashboard`
- `/executions`
- `/batches`
- `/deviations`
- `/capa`
- `/change-control`
- `/training`
- `/audit`
- `/users`

SOP and Evidence routes continue to work as before.

### Design system components added
- `PageHeader`
- `StatusStrip`
- `StatusBadge`
- `LockBanner`

These are intended to be reused across all modules for an audit-friendly, consistent UI.

---

## Soft Blue Theme

The UI theme uses a calm, audit-friendly **soft blue** (sky) for primary actions and active navigation:
- Primary buttons: `sky-600`
- Active sidebar/tabs: `sky-50` + `sky-300` border
- Topbar accent: `sky-100`

---

## Final Themed Build (Blue + Hierarchy)

This build aligns the UI hierarchy:
- Sidebar active: soft glass blue (`sky-50` / `sky-300`)
- Primary buttons: **stand out** with raised glass blue (`sky-100` / `sky-400` + `shadow-sm`)
- Inputs + focus rings: consistent `sky` focus
- Link utility: use className `"link"` for inline links
- Table component: `src/ui/Table.tsx` (ready for future list pages)

---

## SOP List UI

The SOP list (`/sops`) is implemented as a clean enterprise-style **table** using `src/ui/Table.tsx`.
Links use `className="link"` for calm blue emphasis.

---

## Primitives Refactor (Clean Pages)

Additional primitives added for readability:
- `components/Panel.tsx` – standardized container
- `components/Section.tsx` – section header + content wrapper
- `components/Meta.tsx` – label/value rows

Pages refactored to use primitives:
- SOP Upload
- Evidence
- Dashboard + placeholder module pages

---

## Additional Primitives

- `components/EmptyState.tsx` – standardized empty states
- `components/DataItem.tsx` – simple bordered list rows

Refactors:
- SOP detail page uses Panel/Section/Meta/DataItem/EmptyState for readability.
- SOP list page uses Panel/Section/EmptyState.
