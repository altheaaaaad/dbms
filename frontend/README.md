# Frontend (Next.js)

## Quick start

```bash
cd frontend
npm install
npm run dev
```

Set `NEXT_PUBLIC_API_URL` in `.env` (see `.env.example`). By default it points to `http://localhost:8000/api`.

Pages:
- `/` – landing stub
- `/login` – basic login form that calls `POST /auth/login` and shows the JWT

Next steps: add protected routes, store token (httpOnly cookie), and build role-based dashboards.
