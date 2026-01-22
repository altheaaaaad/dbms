# Backend (FastAPI)

## Quick start

1. Create and fill a `.env` (see `.env.example`). Default uses SQLite (file: `pup_rrdms.db`). For production, switch to Postgres (Neon/Supabase).
2. Install dependencies:
   ```bash
   cd backend
   python -m venv .venv
   .venv\Scripts\activate
   pip install -r requirements.txt
   ```
3. Run the API:
   ```bash
   uvicorn app.main:app --reload --port 8000
   ```

On startup the API creates tables and seeds demo users (hashed passwords):
- student@pup.edu.ph / password123
- cic@pup.edu.ph / password123
- associate@pup.edu.ph / password123
- registrar@pup.edu.ph / password123
- admin@pup.edu.ph / password123

## Endpoints
- `GET /health` – service check
- `POST /api/auth/login` – issue access + refresh tokens
- `POST /api/auth/refresh` – rotate refresh, issue new tokens
- `POST /api/auth/logout` – revoke refresh token
- `GET /api/auth/me` – current user info
- `GET /api/requests` – list requests (non-student roles)
- `POST /api/requests` – create request (student)

Next steps: move requests to the database, add migrations, per-route RBAC policies, and document upload with R2 presigned URLs + AV scan.
