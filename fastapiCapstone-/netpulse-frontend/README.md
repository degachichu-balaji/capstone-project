# NetPulse Frontend

React dashboard for registering and monitoring devices through the existing FastAPI service.

## Run locally

Start the backend from `fastapiCapstone-/` in one terminal:

```bash
source .venv/bin/activate
uvicorn app.main:app --reload
```

Start the frontend from `fastapiCapstone-/netpulse-frontend/` in another terminal:

```bash
npm install
npm run dev
```

Open the Vite URL shown in the terminal (normally `http://localhost:5173`). Requests under `/api` are proxied to FastAPI at `http://127.0.0.1:8000`.

## Checks

```bash
npm run lint
npm run build
```
