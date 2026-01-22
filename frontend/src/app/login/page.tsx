"use client";

import { FormEvent, useState } from "react";
import { useRouter } from "next/navigation";
import { login } from "../../lib/api";

export default function LoginPage() {
  const router = useRouter();
  const [email, setEmail] = useState("student@pup.edu.ph");
  const [password, setPassword] = useState("password123");
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    setError(null);
    setLoading(true);
    try {
      const result = await login(email, password);
      localStorage.setItem("access_token", result.access_token);
      localStorage.setItem("refresh_token", result.refresh_token);
      router.push("/dashboard");
    } catch (err: any) {
      setError(err.message ?? "Login failed");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="card">
      <p className="eyebrow">Demo</p>
      <h1>Login</h1>
      <p>Use the seeded demo accounts to try different roles.</p>
      <form onSubmit={handleSubmit} className="form">
        <label className="field">
          <span>Email</span>
          <input
            type="email"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            placeholder="student@pup.edu.ph"
            required
          />
        </label>
        <label className="field">
          <span>Password</span>
          <input
            type="password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            placeholder="password123"
            required
          />
        </label>
        <button type="submit" className="button primary" disabled={loading}>
          {loading ? "Signing in..." : "Sign in"}
        </button>
      </form>

      {error && <p className="error">{error}</p>}

      <div className="note">
        <p>Demo accounts:</p>
        <ul className="list">
          <li>student@pup.edu.ph / password123</li>
          <li>cic@pup.edu.ph / password123</li>
          <li>associate@pup.edu.ph / password123</li>
          <li>registrar@pup.edu.ph / password123</li>
          <li>admin@pup.edu.ph / password123</li>
        </ul>
      </div>
    </div>
  );
}
