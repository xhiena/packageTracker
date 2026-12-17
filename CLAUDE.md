# Package Tracker

FastAPI + PostgreSQL backend (`backend/`) and React + Vite + Tailwind frontend (`frontend/`). Tracking uses the KeyDelivery (kd100.com) API.

## Commands

Backend (Python 3.11, pinned `lxml` does not build on 3.13):

```bash
cd backend
pip install -r requirements.txt
pytest                          # SQLite, coverage on by default, target 80%+
uvicorn app.main:app --reload   # needs backend/.env and a reachable database
```

Frontend:

```bash
cd frontend
npm ci
npm run dev      # port 3000
npm run lint
npm run build
```

Whole stack: `cp backend/.env.example backend/.env`, set `SECRET_KEY`, then `docker-compose up --build`.

## Layout

- `backend/app/api/`: routes, Pydantic schemas, auth dependencies
- `backend/app/core/`: settings and security
- `backend/app/strategies/keydelivery.py`: the only tracking provider
- `backend/app/data/carriers.py`: valid carrier ids
- `frontend/src/services/api.js`: all backend calls go through here
- `docs/intents/`: planned features and known follow-ups

`instructions-copilot.md` and the `*_SUMMARY.md` files are historical. Where they disagree with the code, the code wins.

## Rules

- Configuration comes from `backend/.env`. Don't add fallbacks for secrets in code or in Compose.
- `SECRET_KEY` is required. Tests set their own in `backend/conftest.py`.
- Tokens with a `type` claim (such as password reset) must never authenticate a request.
- Every package query is filtered by the current user.
- Carrier ids must exist in `carriers.py` (Correos is `spain_correos_es`, DHL Express is `dhlen`). `auto` means not detected yet.
- Tests must not call KeyDelivery or send email: mock them.
- New features start from an intent in `docs/intents/`. Resolve its open questions first.
- No attribution footers or co-author lines in commits, pull requests or files.

## Gotchas

- There are no migrations: tables are created at startup, so changing a model does not alter an existing database.
- The default `DATABASE_URL` host is `db` (Compose). Override it to run outside Docker.
- The frontend reads `VITE_API_URL`, not `REACT_APP_API_URL`.
- The KeyDelivery detection response shape has not been verified against the real API.
