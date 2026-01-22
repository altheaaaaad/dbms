import Link from "next/link";

export default function Home() {
  return (
    <div className="card">
      <p className="eyebrow">Prototype</p>
      <h1>PUP Registrar RRDMS</h1>
      <p>
        Minimal scaffold: frontend on Next.js (free Vercel), backend on FastAPI (Render/Fly), Postgres (Neon), Redis (Upstash),
        and object storage (Cloudflare R2).
      </p>
      <div className="actions">
        <Link href="/login" className="button primary">
          Go to Login
        </Link>
        <a href="http://localhost:8000/docs" className="button ghost">
          API Docs
        </a>
      </div>
      <ul className="list">
        <li>Student: request records, track status.</li>
        <li>College in Charge: manage dept students, request archives.</li>
        <li>Records Associate: archive and restore requests.</li>
        <li>Registrar/Admin: approve, price services, export graduates.</li>
      </ul>
    </div>
  );
}
