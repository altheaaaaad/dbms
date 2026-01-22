"use client";

import { useRouter } from "next/navigation";
import { useEffect, useState } from "react";
import { 
  fetchCurrentUser, 
  fetchMyRequests, 
  fetchServices, 
  fetchStudentProfile,
  fetchRequestDetails,
  uploadPaymentProof,
  createRequest, 
  User,
  StudentProfile,
  RequestDetail
} from "@/lib/requests";

interface Request {
  id: number;
  type: string;
  notes: string | null;
  status: string;
  student_email: string;
}

interface Service {
  id: number;
  service_type: string;
  description: string;
  amount: number;
  currency: string;
}

export default function StudentDashboard() {
  const router = useRouter();
  const [user, setUser] = useState<User | null>(null);
  const [profile, setProfile] = useState<StudentProfile | null>(null);
  const [requests, setRequests] = useState<Request[]>([]);
  const [services, setServices] = useState<Service[]>([]);
  const [loading, setLoading] = useState(true);
  const [showForm, setShowForm] = useState(false);
  const [selectedService, setSelectedService] = useState("");
  const [notes, setNotes] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [submitting, setSubmitting] = useState(false);
  const [selectedRequest, setSelectedRequest] = useState<RequestDetail | null>(null);
  const [showDetailsModal, setShowDetailsModal] = useState(false);
  const [paymentProofUrl, setPaymentProofUrl] = useState("");
  const [uploadingProof, setUploadingProof] = useState(false);

  useEffect(() => {
    const token = localStorage.getItem("access_token");
    if (!token) {
      router.push("/login");
      return;
    }

    Promise.all([
      fetchCurrentUser(token),
      fetchMyRequests(token),
      fetchServices(token),
      fetchStudentProfile(token),
    ])
      .then(([userData, requestsData, servicesData, profileData]) => {
        if (userData.role !== "student") {
          router.push("/dashboard/staff");
          return;
        }
        setUser(userData);
        setRequests(requestsData);
        setServices(servicesData);
        setProfile(profileData);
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

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setSubmitting(true);

    const token = localStorage.getItem("access_token");
    if (!token) return;

    try {
      const newRequest = await createRequest(token, selectedService, notes);
      setRequests([newRequest, ...requests]);
      setShowForm(false);
      setSelectedService("");
      setNotes("");
    } catch (err: any) {
      setError(err.message || "Failed to create request");
    } finally {
      setSubmitting(false);
    }
  };

  const handleViewDetails = async (requestId: number) => {
    const token = localStorage.getItem("access_token");
    if (!token) return;

    try {
      const details = await fetchRequestDetails(token, requestId);
      setSelectedRequest(details);
      setShowDetailsModal(true);
    } catch (err: any) {
      setError(err.message || "Failed to fetch request details");
    }
  };

  const handleUploadProof = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!selectedRequest || !paymentProofUrl.trim()) return;

    const token = localStorage.getItem("access_token");
    if (!token) return;

    setUploadingProof(true);
    try {
      await uploadPaymentProof(token, selectedRequest.id, paymentProofUrl);
      // Refresh details
      const updatedDetails = await fetchRequestDetails(token, selectedRequest.id);
      setSelectedRequest(updatedDetails);
      setPaymentProofUrl("");
      // Refresh requests list
      const updatedRequests = await fetchMyRequests(token);
      setRequests(updatedRequests);
    } catch (err: any) {
      setError(err.message || "Failed to upload payment proof");
    } finally {
      setUploadingProof(false);
    }
  };

  if (loading) {
    return (
      <div className="card">
        <p>Loading...</p>
      </div>
    );
  }

  return (
    <div>
      <div className="card" style={{ marginBottom: "16px" }}>
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
          <div>
            <p className="eyebrow">Student Dashboard</p>
            <h1 style={{ margin: "4px 0" }}>{user?.email}</h1>
            {profile && (
              <div style={{ marginTop: "8px", color: "#64748b", fontSize: "14px" }}>
                <p style={{ margin: "2px 0" }}>
                  <strong>{profile.first_name} {profile.middle_name ? profile.middle_name + " " : ""}{profile.last_name}</strong>
                </p>
                <p style={{ margin: "2px 0" }}>Student #: {profile.student_number}</p>
                <p style={{ margin: "2px 0" }}>{profile.program_name} - Year {profile.year_level}</p>
                <p style={{ margin: "2px 0" }}>{profile.department_name}</p>
              </div>
            )}
          </div>
          <button onClick={handleLogout} className="button ghost">
            Logout
          </button>
        </div>
      </div>

      <div className="card" style={{ marginBottom: "16px" }}>
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: "12px" }}>
          <h2 style={{ margin: 0 }}>My Requests</h2>
          <button onClick={() => setShowForm(!showForm)} className="button primary">
            {showForm ? "Cancel" : "New Request"}
          </button>
        </div>

        {showForm && (
          <form onSubmit={handleSubmit} className="form" style={{ marginBottom: "16px", padding: "12px", background: "#f8fafc", borderRadius: "8px" }}>
            <label className="field">
              <span>Service Type</span>
              <select value={selectedService} onChange={(e) => setSelectedService(e.target.value)} required>
                <option value="">Select a service...</option>
                {services.map((svc) => (
                  <option key={svc.id} value={svc.service_type}>
                    {svc.description} - ₱{svc.amount}
                  </option>
                ))}
              </select>
            </label>
            <label className="field">
              <span>Notes (optional)</span>
              <textarea
                value={notes}
                onChange={(e) => setNotes(e.target.value)}
                placeholder="Add any additional details..."
                rows={3}
              />
            </label>
            {error && <p className="error">{error}</p>}
            <button type="submit" className="button primary" disabled={submitting}>
              {submitting ? "Submitting..." : "Submit Request"}
            </button>
          </form>
        )}

        {requests.length === 0 ? (
          <p style={{ color: "#64748b" }}>No requests yet. Click "New Request" to get started.</p>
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
                  cursor: "pointer",
                  transition: "background 0.2s"
                }}
                onClick={() => handleViewDetails(req.id)}
                onMouseEnter={(e) => e.currentTarget.style.background = "#f1f5f9"}
                onMouseLeave={(e) => e.currentTarget.style.background = "#f8fafc"}
              >
                <div style={{ display: "flex", justifyContent: "space-between", marginBottom: "4px" }}>
                  <strong>{req.type}</strong>
                  <span style={{ 
                    padding: "2px 8px", 
                    borderRadius: "4px", 
                    fontSize: "12px", 
                    background: 
                      req.status === "submitted" ? "#dbeafe" :
                      req.status === "approved" ? "#d1fae5" :
                      req.status === "denied" ? "#fee2e2" :
                      req.status === "fulfilled" ? "#e0e7ff" :
                      "#f1f5f9",
                    color: 
                      req.status === "submitted" ? "#1e40af" :
                      req.status === "approved" ? "#065f46" :
                      req.status === "denied" ? "#991b1b" :
                      req.status === "fulfilled" ? "#3730a3" :
                      "#475569"
                  }}>
                    {req.status}
                  </span>
                </div>
                {req.notes && <p style={{ margin: "4px 0 0 0", color: "#64748b", fontSize: "14px" }}>{req.notes}</p>}
              </div>
            ))}
          </div>
        )}
      </div>

      {/* Request Details Modal */}
      {showDetailsModal && selectedRequest && (
        <div 
          style={{
            position: "fixed",
            top: 0,
            left: 0,
            right: 0,
            bottom: 0,
            background: "rgba(0,0,0,0.5)",
            display: "flex",
            alignItems: "center",
            justifyContent: "center",
            zIndex: 1000,
            padding: "16px"
          }}
          onClick={() => setShowDetailsModal(false)}
        >
          <div 
            className="card" 
            style={{ 
              maxWidth: "600px", 
              width: "100%", 
              maxHeight: "80vh", 
              overflow: "auto" 
            }}
            onClick={(e) => e.stopPropagation()}
          >
            <div style={{ display: "flex", justifyContent: "space-between", marginBottom: "16px" }}>
              <h2 style={{ margin: 0 }}>Request Details</h2>
              <button onClick={() => setShowDetailsModal(false)} className="button ghost">
                Close
              </button>
            </div>

            <div style={{ marginBottom: "16px" }}>
              <p style={{ margin: "4px 0", fontSize: "14px", color: "#64748b" }}>Request ID</p>
              <p style={{ margin: "0", fontWeight: "bold" }}>#{selectedRequest.id}</p>
            </div>

            <div style={{ marginBottom: "16px" }}>
              <p style={{ margin: "4px 0", fontSize: "14px", color: "#64748b" }}>Document Type</p>
              <p style={{ margin: "0", fontWeight: "bold" }}>{selectedRequest.request_type}</p>
            </div>

            <div style={{ marginBottom: "16px" }}>
              <p style={{ margin: "4px 0", fontSize: "14px", color: "#64748b" }}>Price</p>
              <p style={{ margin: "0", fontWeight: "bold" }}>₱{selectedRequest.price_snapshot}</p>
            </div>

            <div style={{ marginBottom: "16px" }}>
              <p style={{ margin: "4px 0", fontSize: "14px", color: "#64748b" }}>Status</p>
              <span style={{ 
                padding: "4px 12px", 
                borderRadius: "4px", 
                fontSize: "14px", 
                fontWeight: "bold",
                background: 
                  selectedRequest.status === "submitted" ? "#dbeafe" :
                  selectedRequest.status === "approved" ? "#d1fae5" :
                  selectedRequest.status === "denied" ? "#fee2e2" :
                  selectedRequest.status === "fulfilled" ? "#e0e7ff" :
                  "#f1f5f9",
                color: 
                  selectedRequest.status === "submitted" ? "#1e40af" :
                  selectedRequest.status === "approved" ? "#065f46" :
                  selectedRequest.status === "denied" ? "#991b1b" :
                  selectedRequest.status === "fulfilled" ? "#3730a3" :
                  "#475569"
              }}>
                {selectedRequest.status}
              </span>
            </div>

            {selectedRequest.notes && (
              <div style={{ marginBottom: "16px" }}>
                <p style={{ margin: "4px 0", fontSize: "14px", color: "#64748b" }}>Notes</p>
                <p style={{ margin: "0" }}>{selectedRequest.notes}</p>
              </div>
            )}

            {/* Payment Proof Section */}
            <div style={{ marginBottom: "16px", padding: "12px", background: "#f8fafc", borderRadius: "8px" }}>
              <p style={{ margin: "0 0 8px 0", fontSize: "14px", fontWeight: "bold" }}>Payment Proof</p>
              {selectedRequest.payment_proof_url ? (
                <div>
                  <a 
                    href={selectedRequest.payment_proof_url} 
                    target="_blank" 
                    rel="noopener noreferrer"
                    style={{ color: "#2563eb", textDecoration: "underline" }}
                  >
                    View Payment Proof
                  </a>
                </div>
              ) : (
                <form onSubmit={handleUploadProof} className="form" style={{ marginTop: "8px" }}>
                  <label className="field">
                    <span>Upload Payment Proof URL</span>
                    <input
                      type="url"
                      value={paymentProofUrl}
                      onChange={(e) => setPaymentProofUrl(e.target.value)}
                      placeholder="https://example.com/payment-proof.jpg"
                      required
                    />
                  </label>
                  <button type="submit" className="button primary" disabled={uploadingProof}>
                    {uploadingProof ? "Uploading..." : "Upload"}
                  </button>
                </form>
              )}
            </div>

            {/* Status History Timeline */}
            <div style={{ marginBottom: "16px" }}>
              <h3 style={{ margin: "0 0 12px 0", fontSize: "16px" }}>Status History</h3>
              <div style={{ display: "flex", flexDirection: "column", gap: "12px" }}>
                {selectedRequest.status_history.map((history, index) => (
                  <div 
                    key={history.id}
                    style={{
                      padding: "12px",
                      background: "#f8fafc",
                      borderRadius: "8px",
                      borderLeft: "3px solid #3b82f6",
                      position: "relative"
                    }}
                  >
                    <div style={{ display: "flex", justifyContent: "space-between", marginBottom: "4px" }}>
                      <span style={{ fontWeight: "bold", color: "#1e40af" }}>
                        {history.from_status ? `${history.from_status} → ` : ""}{history.to_status}
                      </span>
                      <span style={{ fontSize: "12px", color: "#64748b" }}>
                        {new Date(history.changed_at).toLocaleString()}
                      </span>
                    </div>
                    <p style={{ margin: "4px 0", fontSize: "14px", color: "#64748b" }}>
                      by {history.changed_by_email}
                    </p>
                    {history.notes && (
                      <p style={{ margin: "4px 0 0 0", fontSize: "14px" }}>{history.notes}</p>
                    )}
                  </div>
                ))}
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
