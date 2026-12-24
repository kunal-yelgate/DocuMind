# Local development

## Supported versions

- Python 3.11 or newer (3.11 is the minimum supported version)
- Node.js 20 or newer
- npm 10 or newer
- Docker Engine with Docker Compose

## Initial setup

From the repository root:

```powershell
Copy-Item .env.example .env
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
npm install
docker compose up -d postgres
docker compose ps
```

Edit `.env` before use if you want values that differ from the placeholders. Never commit `.env` or real credentials.

## Run the application

Start the API:

```powershell
python -m uvicorn backend.api.app.main:app --reload --host 127.0.0.1 --port 8000
```

Start the web application in another terminal:

```powershell
npm run dev:web
```

- API health: <http://127.0.0.1:8000/health>
- API documentation: <http://127.0.0.1:8000/docs>
- Web application: <http://localhost:3000>

## Verification commands

```powershell
docker compose exec postgres pg_isready -U documind -d documind
npm run test:python
npm run lint:python
npm run format:python
npm run typecheck:python
npm run lint:web
npm run typecheck:web
npm run build:web
```

## Shutdown

```powershell
docker compose stop postgres
```

## Reset local state

This removes the local PostgreSQL volume and all database data:

```powershell
docker compose down -v
docker compose up -d postgres
```
