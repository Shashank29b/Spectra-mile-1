# Milestone 1: Inspection Images — Implementation Plan

Stack: Django + DRF + Postgres · RustFS (local S3) via Boto3 presigned URLs · Vue 3 + TS + Pinia + Axios + Vuetify · Mapbox GL JS.
Rule: one step = one small commit. Don't start the next step until the current one's "Check" passes and you can explain the diff.

---

## Phase 0 — Setup
- [x] **0.1** Add yourself to the docker group: `sudo usermod -aG docker $USER`, then log out and back in. Check: `docker ps` works without sudo.
- [x] **0.2** Project folder with `.gitignore` and `docker-compose.yml` (Postgres + RustFS).
- [x] **0.3** `docker compose up -d`. Check: Postgres is healthy and RustFS answers on http://localhost:9000.
- [x] **0.4** Back-end venv with django, djangorestframework, psycopg, boto3, python-dotenv, django-cors-headers, pytest, pytest-django and moto. Save the list to `requirements.txt`.
- [x] **0.5** `git init` and the first commit ("chore: scaffold sandbox project").

## Phase 1 — Back end: the Inspection model
- [x] **1.1** `django-admin startproject config .` plus `startapp inspections`.
- [x] **1.2** `settings.py` reads `.env` (DB, S3 endpoint/keys/bucket, CORS origin). Add `.env.example` with dummy values. Check: `.env` is ignored by git.
- [x] **1.3** Point Django at Postgres. Check: `python manage.py migrate` runs without errors.
- [x] **1.4** `Inspection` model with `title`, `notes` (blank), `latitude`/`longitude` (nullable decimals), `s3_key` (unique), `content_type`, `created_at` and `updated_at`.
- [x] **1.5** Constraints: latitude must be between −90 and 90, longitude between −180 and 180, and lat/lng are either both set or both null. Check: a migration is created and applied.
- [ ] **1.6** Register the model in the admin. Check: you can add a row by hand in /admin.

## Phase 2 — Back end: CRUD API (no S3 yet)
- [ ] **2.1** `InspectionSerializer`. `title` is required, trimmed and at most 200 characters, and `s3_key` is read-only after create.
- [ ] **2.2** `InspectionViewSet` (list, retrieve, create, partial_update, destroy) plus a router at `/api/inspections/`.
- [ ] **2.3** Pagination: `PageNumberPagination`, page size 12, newest first.
- [ ] **2.4** Error shape: validation errors come back as `{field: [msg]}` with status 400, and a missing record gives 404.
- [ ] **2.5** Check by hand with curl or Bruno: create → list → get → patch → delete.

## Phase 3 — Back-end tests (pytest)
- [ ] **3.1** pytest-django config, `conftest.py` and an API client fixture.
- [ ] **3.2** Happy path: create, list (paginated), retrieve, patch, delete.
- [ ] **3.3** Invalid input: blank title, lat out of range, only lat without lng, unknown id → 404.
- [ ] **3.4** Duplicate: the same `s3_key` twice → 400.
- [ ] **3.5** Check: `pytest` passes. Commit.

## Phase 4 — Back end: S3 presigned URLs
- [ ] **4.1** `inspections/storage.py`: one place that builds the Boto3 client from settings (endpoint URL, keys, region).
- [ ] **4.2** `POST /api/uploads/presign/` with `{filename, content_type, size}`. It validates the type (JPEG only) and size (≤ 10 MB), creates the key `uploads/<uuid>.jpg` and returns `{key, url}` (a PUT that expires in 5 minutes).
- [ ] **4.3** Create the inspection only after the upload: `POST /api/inspections/` with that `key`. The back end runs `head_object` to confirm the file exists, and returns 400 if it doesn't.
- [ ] **4.4** Read URLs: the serializer adds `image_url`, a presigned GET that expires in 15 minutes. Write the expiry down in the README.
- [ ] **4.5** On delete, remove the S3 object and then the DB row (inside a transaction, logging any S3 failure).
- [ ] **4.6** `manage.py setup_bucket`: creates the private bucket and its CORS rule for `http://localhost:5173` (PUT and GET). Check: an unsigned GET returns 403.
- [ ] **4.7** Tests with moto: presign returns a URL, a bad type or size is rejected, create without an uploaded object fails, and delete removes the object. Check: `pytest` passes. Commit.

## Phase 5 — Front end: setup + upload
- [ ] **5.1** Vite + Vue 3 + TS project, adding Vuetify, Pinia, Axios and exifr.
- [ ] **5.2** Folders: `api/` (axios calls), `types/` (Inspection), `stores/` (Pinia) and `components/`.
- [ ] **5.3** `types/inspection.ts` and `api/inspections.ts` (list/get/create/update/remove/presign).
- [ ] **5.4** `stores/inspections.ts`: items, page, selectedId, loading and error, plus its actions.
- [ ] **5.5** `UploadDialog.vue`: pick multiple files, reject non-JPEG or files over 10 MB, read GPS with exifr, and show a preview list with the filename as title and the coordinates or "No GPS".
- [ ] **5.6** Upload flow for each file: presign → `PUT` (same Content-Type) → create the record. A failure shows an error on that file and creates no record.
- [ ] **5.7** Check: upload 3 photos (one without GPS) and see the rows in Postgres and the objects in RustFS. Commit.

## Phase 6 — Front end: gallery + detail
- [ ] **6.1** `InspectionGallery.vue`: cards with thumbnail, title and coordinates, plus loading, error and empty states.
- [ ] **6.2** Next/previous pagination buttons tied to the store.
- [ ] **6.3** `InspectionDetail.vue`: a side panel with the large image and all metadata, and arrows for the next/previous inspection.
- [ ] **6.4** Check: refreshing the page still shows the data, and new uploads appear without a refresh. Commit.

## Phase 7 — Map
- [ ] **7.1** Get a Mapbox token and put it in `frontend/.env` as `VITE_MAPBOX_TOKEN` (never committed).
- [ ] **7.2** `InspectionMap.vue`: build a GeoJSON FeatureCollection from the store (lng first!), with a circle layer and only inspections that have coordinates.
- [ ] **7.3** Clicking a marker selects the inspection and opens a popup with its thumbnail and title.
- [ ] **7.4** Selection stays in sync both ways: a selected card highlights its marker, and a clicked marker highlights its card.
- [ ] **7.5** Fit the map to the markers, with a fallback when there are no markers. Commit.

## Phase 8 — Edit + delete
- [ ] **8.1** Edit form for title and notes, showing the server's 400 errors next to each field.
- [ ] **8.2** The change shows in the gallery, detail panel and map without a refresh.
- [ ] **8.3** Delete with a confirm dialog. The card, marker and S3 object are removed. Commit.

## Phase 9 — Finish
- [ ] **9.1** README: prerequisites, `docker compose up`, back-end and front-end setup, `.env` from `.env.example`, URL expiry times and running the tests.
- [ ] **9.2** Fresh-clone test: follow the README in a new folder and confirm it works.
- [ ] **9.3** Check the acceptance criteria one by one (SYLLABUS.md → Milestone 1).
- [ ] **9.4** Scope check with your buddy, then the MR with clear commits, then the demo.
