"use client";

import { useRouter } from "next/navigation";
import { useEffect, useState } from "react";
import { fetchCurrentUser, User } from "@/lib/requests";

export default function DashboardPage() {
  const router = useRouter();
  const [user, setUser] = useState<User | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const token = localStorage.getItem("access_token");
    if (!token) {
      router.push("/login");
      return;
    }

    fetchCurrentUser(token)
      .then((userData) => {
        setUser(userData);
        // Redirect based on role
        if (userData.role === "student") {
          router.push("/dashboard/student");
        } else if (["registrar", "admin", "college_in_charge", "records_associate"].includes(userData.role)) {
          router.push("/dashboard/staff");
        }
      })
      .catch(() => {
        localStorage.removeItem("access_token");
        router.push("/login");
      })
      .finally(() => setLoading(false));
  }, [router]);

  if (loading) {
    return (
      <div className="card">
        <p>Loading...</p>
      </div>
    );
  }

  return (
    <div className="card">
      <h1>Dashboard</h1>
      <p>Redirecting...</p>
    </div>
  );
}
