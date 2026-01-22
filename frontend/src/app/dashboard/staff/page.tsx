"use client";

import { useRouter } from "next/navigation";
import { useEffect, useState } from "react";
import { fetchCurrentUser, fetchAllRequests, approveRequest, denyRequest, fulfillRequest, User } from "@/lib/requests";

interface Request {
  id: number;
  type: string;
  notes: string | null;
  status: string;
  student_email: string;
}

export default function StaffDashboard() {
  const router = useRouter();
  const [user, setUser] = useState<User | null>(null);
  const [requests, setRequests] = useState<Request[]>([]);
  const [loading, setLoading] = useState(true);
  const [actionLoading, setActionLoading] = useState<number | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const token = localStorage.getItem("access_token");
    if (!token) {
      router.push("/login");
      return;
    }

    Promise.all([fetchCurrentUser(token), fetchAllRequests(token)])
      .then(([userData, requestsData]) => {
        if (userData.role === "student") {
          router.push("/dashboard/student");
          return;
        }
        setUser(userData);
        setRequests(requestsData);
      })
      .catch(() => {
        localStorage.removeItem("access_token");
        router.push("/login");
      })
      .finally(() => setLoading(false));
  }, [router]);

  const handleLogout = () => {
    localStorage.removeItem("access_token");
    router.push("/login");
  };

  const handleAction = async (requestId: number, action: "approve" | "deny" | "fulfill") => {
    const token = localStorage.getItem("access_token");
    if (!token) return;

    setActionLoading(requestId);
    setError(null);

    try {
      if (action === "approve") {
        await approveRequest(token, requestId);
      } else if (action === "deny") {
        await denyRequest(token, requestId);
      } else {
        await fulfillRequest(token, requestId);
      }

      // Refresh requests
      const updatedRequests = await fetchAllRequests(token);
      setRequests(updatedRequests);
    } catch (err: any) {
      setError(err.message || `Failed to ${action} request`);
    } finally {
      setActionLoading(null);
    }
  };

  if (loading) {
    return (
      <div className="card">
        <p>Loading...</p>
      </div>
    );
  }

  const canApprove = user?.role === "registrar" || user?.role === "admin";
  const canFulfill = canApprove || user?.role === "records_associate";

  return (
    <div>
      <div className="card" style={{ marginBottom: "16px" }}>
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
          <div>
            <p className="eyebrow">{user?.role.replace(/_/g, " ").toUpperCase()} Dashboard</p>
            <h1 style={{ margin: "4px 0" }}>{user?.email}</h1>
          </div>
          <button onClick={handleLogout} className="button ghost">
            Logout
          </button>
        </div>
      </div>

      <div className="card">
        <h2 style={{ marginTop: 0 }}>All Requests</h2>

        {error && <p className="error" style={{ marginBottom: "12px" }}>{error}</p>}

        {requests.length === 0 ? (
          <p style={{ color: "#64748b" }}>No requests found.</p>
        ) : (
          <div style={{ display: "flex", flexDirection: "column", gap: "8px" }}>
            {requests.map((req) => (
              <div
                key={req.id}
                style={{
                  padding: "12px",
                  background: "#f8fafc",
                  borderRadius: "8px",
                  border: "1px solid #e2e8f0",
                }}
              >
                <div style={{ display: "flex", justifyContent: "space-between", marginBottom: "8px" }}>
                  <div>
                    <strong>{req.type}</strong>
                    <span style={{ marginLeft: "8px", color: "#64748b", fontSize: "14px" }}>
                      by {req.student_email}
                    </span>
                  </div>
                  <span
                    style={{
                      padding: "2px 8px",
                      borderRadius: "4px",
                      fontSize: "12px",
                      background:
                        req.status === "submitted"
                          ? "#dbeafe"
                          : req.status === "approved"
                          ? "#d1fae5"
                          : req.status === "denied"
                          ? "#fee2e2"
                          : req.status === "fulfilled"
                          ? "#e0e7ff"
                          : "#f1f5f9",
                      color:
                        req.status === "submitted"
                          ? "#1e40af"
                          : req.status === "approved"
                          ? "#065f46"
                          : req.status === "denied"
                          ? "#991b1b"
                          : req.status === "fulfilled"
                          ? "#3730a3"
                          : "#475569",
                    }}
                  >
                    {req.status}
                  </span>
                </div>
                {req.notes && (
                  <p style={{ margin: "0 0 8px 0", color: "#64748b", fontSize: "14px" }}>{req.notes}</p>
                )}

                {/* Action buttons */}
                <div style={{ display: "flex", gap: "8px", marginTop: "8px" }}>
                  {canApprove && req.status === "submitted" && (
                    <>
                      <button
                        onClick={() => handleAction(req.id, "approve")}
                        disabled={actionLoading === req.id}
                        className="button primary"
                        style={{ fontSize: "12px", padding: "6px 12px" }}
                      >
                        {actionLoading === req.id ? "..." : "Approve"}
                      </button>
                      <button
                        onClick={() => handleAction(req.id, "deny")}
                        disabled={actionLoading === req.id}
                        className="button ghost"
                        style={{ fontSize: "12px", padding: "6px 12px" }}
                      >
                        {actionLoading === req.id ? "..." : "Deny"}
                      </button>
                    </>
                  )}
                  {canFulfill && req.status === "approved" && (
                    <button
                      onClick={() => handleAction(req.id, "fulfill")}
                      disabled={actionLoading === req.id}
                      className="button primary"
                      style={{ fontSize: "12px", padding: "6px 12px" }}
                    >
                      {actionLoading === req.id ? "..." : "Mark Fulfilled"}
                    </button>
                  )}
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
