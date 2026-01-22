# PUP Registrar RRDMS (prototype)

Free-tier friendly scaffold: FastAPI backend + Next.js frontend.

## Stack
- Frontend: Next.js (React), ready for Vercel free tier.
- Backend: FastAPI with SQLModel auth (hashed passwords, refresh tokens), ready for Render/Fly free service.
- Database: SQLite locally; switch to Neon/Supabase Postgres for production (adjust `DATABASE_URL`).
- Cache/queues: Upstash Redis free tier.
- Storage: Cloudflare R2 free tier.
- Email: Resend free dev tier.

## Run locally

### Backend
```bash
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

### Frontend
```bash
cd frontend
npm install
npm run dev
```

Then open http://localhost:3000 and log in with a demo user (see backend README).

## Deployment sketch (all free tiers)
- Vercel (frontend) → set `NEXT_PUBLIC_API_URL` to your backend URL.
- Render free web service (backend) → add env vars from `.env.example`.
- Neon for Postgres → connect via `DATABASE_URL`.
- Upstash Redis for rate limiting/queues → `REDIS_URL`.
- Cloudflare R2 for documents → set `R2_*` env vars and use presigned uploads.

Hardening needed before prod: real database models, password hashing, refresh tokens, audit logging, presigned uploads with AV scan, and RBAC checks per endpoint.
