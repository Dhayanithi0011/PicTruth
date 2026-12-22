# PicTruth-CH: Change Analysis and Verification

## Status

| Check | Result |
|-------|--------|
| Frontend production build (`vite build`) | Passes. Warning only: main bundle is about 960 kB (298 kB gzipped). |
| Frontend lint (`eslint .`) | Passes after the Navbar fix below. The old import fails with `no-unused-vars`. |
| Backend API tests (`pytest`, 16 tests) | All pass on Python 3.11 with the pinned `requirements.txt` web stack (supabase 2.3.4, gotrue 2.4.2, httpx 0.25.2, fastapi 0.121.2, pydantic 2.12.4). Uses stubs for TensorFlow, the model files and Supabase. |
| Real model inference (EfficientNet + XGBoost) | **Not verified.** The sandbox cannot run TensorFlow 2.12 on Python 3.13 and cannot read the binary model files. |
| Live Supabase (schema, RLS, auth) | **Not verified.** Needs the schema run in a real project. |

Verification was done in a sandbox copy of the project, with the same source and config files. Re-run it in your environment:

```
cd backend
python -m pip install -r requirements.txt pytest
python -m pytest tests -q

cd ../frontend
npm install
npm run lint
npm run build
```

## Findings

| # | Area | Problem | Status |
|---|------|---------|--------|
| 1 | `backend/app/main.py`, `history.py` | History endpoints had no auth. Anyone could read or delete any user's history by ID. The service-role key bypasses RLS. | Fixed. Token-based auth; delete checks ownership. Tested. |
| 2 | `backend/app/model_*.py` | A failed model load returned 0% AI / 100% real as a normal result. | Fixed. Returns 503. Tested. |
| 3 | `ImageUpload.jsx`, `main.py` | Each scan was saved twice. The History page hid this with a dedupe that also hid genuine repeat scans. | Fixed. One row per scan. Tested. |
| 4 | `model_ai.py`, `model_edit.py` | Two copies of EfficientNetB0 loaded. Inference blocked the event loop. | Fixed. One shared extractor; inference in a threadpool. |
| 5 | `backend/app/main.py` | No upload type or size limit. Errors leaked exception text. | Fixed. 415 / 413 / 400 responses. Tested. |
| 6 | `backend/` | Schema not in repo. Frontend read a non-existent `image_url` column. | Fixed. `supabase/schema.sql` added; `image_url` removed. |
| 7 | `backend/start.sh` | Empty file. | Fixed. |
| 8 | `frontend/src/components/Navbar.jsx` | Unused `supabase` import fails `npm run lint`. | Fixed. |
| 9 | `frontend/src/pages/Login.jsx` | A network error left the button stuck on "Signing in...". | Fixed. Error shown; button resets. |
| 10 | `backend/generate_dummy_models.py` | Wrote into `models/` under the wrong name (`xgb_image_edit.joblib`) with 10 features. Could overwrite real models and would not match the 1280-dim embeddings. | Fixed. Writes to `models_dummy/` with the app's filenames and 1280 features. Not read by the app. |

## Corrections to the earlier report

- `EditedVsOriginal.jsx` is **not empty**. It contains the Edit Detection page and is used by the router.
- The empty `.jsx` files are `components/ResultCard.jsx` and `components/Loader.jsx`. Neither is imported. They are harmless to the build and lint, and can be deleted.

## Changes by directory

### `backend/app/`
- `auth.py` (new): verifies the Supabase bearer token and returns the user ID. `optional_user_id` allows anonymous scans. `required_user_id` returns 401.
- `db.py` (new): one Supabase client. Fails with a clear message if env vars are missing.
- `history.py`: save raises on failure; delete is limited to the caller's rows; reads are limited to 200 rows; probabilities are clamped to [0, 1].
- `model_common.py` (new): shared EfficientNetB0; `EmbeddingClassifier` base class; lock around Keras `predict`; raises when the model is missing.
- `model_ai.py`, `model_edit.py`: thin subclasses of `EmbeddingClassifier`.
- `main.py`: `from __future__ import annotations` for `str | None` on older Python; upload checks; threadpool inference; 503 when a model is missing; history failures reported as `saved: false`; `POST /history` removed; `GET /history` and `DELETE /history/{id}` require sign-in; `/health` reports model readiness; CORS from `CORS_ORIGINS`.

### `backend/tests/` (new)
- `conftest.py`: stubs TensorFlow and the Supabase client before `app` is imported, so no real Supabase client is built. Earlier versions failed under the pinned `supabase==2.3.4` with "Invalid API key".
- `test_api.py`: 16 tests covering health, anonymous and signed-in scans, forged `user_id` ignored, labels, 415/413/400/503, failed history write, history visibility, cross-user delete blocked, own delete, 401 on protected routes, and the removed POST route.

### `backend/supabase/schema.sql` (new)
- `history` table with check constraints, an index on `(user_id, created_at desc)`, and RLS policies for select and delete by owner. Review against your existing table before running.

### `backend/start.sh` and `backend/start.ps1` (new)
- `start.sh` starts uvicorn on `HOST`/`PORT` for Git Bash or WSL. It does not run in Windows PowerShell.
- `start.ps1` does the same for PowerShell: `.\start.ps1`. Defaults to `127.0.0.1:8000`.

### `frontend/src/`
- `utils/api.js`: sends the session token; no user ID from the browser; `errorMessage` helper.
- `components/ImageUpload.jsx`: no double save; client-side type and size checks; inline errors; object URL cleanup.
- `components/Navbar.jsx`: removed unused import.
- `pages/Login.jsx`: error handling for network failures; `required` and `minLength` on inputs; password toggle is a button.
- `pages/History.jsx`: no dedupe; no `image_url`; sign-in prompt; inline errors.

## Breaking changes
- `POST /history` removed.
- `GET /history/{user_id}` is now `GET /history` and requires a token.
- Predict endpoints ignore `?user_id=`.

## Not changed (recommended next)
- `backend/requirements.txt` still pins training-only packages (albumentations, jax, tensorboard and others). Trim after a successful run.
- `frontend` bundle is about 960 kB. Lazy-load the History page (which pulls in jsPDF) and the Edit/AI pages with `React.lazy`.
- `backend/.env` holds the service-role key. Check it was never committed: `git log --all -- backend/.env`. If it was, rotate the key.
- `App.jsx` has no route guard. History handles signed-out users itself.
- `Home.jsx` "Model Status" links to `/home`. There is no status page yet.
- Real model verification: run `python -m pytest tests -q` and then start the server, check `/health` reports both models ready, and send one real image to each endpoint.

## Git
The repository has a `.git` folder. These changes are uncommitted. Review with `git diff` before committing.
