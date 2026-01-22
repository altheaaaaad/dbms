import { API_BASE } from "./api";

export interface User {
  id: number;
  email: string;
  role: string;
  department_id?: number | null;
}

export interface StudentProfile {
  id: number;
  student_number: string;
  first_name: string;
  middle_name: string | null;
  last_name: string;
  program_name: string;
  department_name: string;
  year_level: number;
  email: string;
}

export interface StatusHistory {
  id: number;
  from_status: string | null;
  to_status: string;
  changed_by_email: string;
  changed_at: string;
  notes: string | null;
}

export interface RequestDetail {
  id: number;
  student_email: string;
  student_name: string;
  request_type: string;
  notes: string | null;
  status: string;
  price_snapshot: number;
  payment_proof_url: string | null;
  created_at: string;
  updated_at: string;
  status_history: StatusHistory[];
}

export async function fetchCurrentUser(token: string): Promise<User> {
  const res = await fetch(`${API_BASE}/auth/me`, {
    headers: { Authorization: `Bearer ${token}` },
  });

  if (!res.ok) {
    throw new Error("Failed to fetch user");
  }

  return res.json();
}

export async function fetchMyRequests(token: string) {
  const res = await fetch(`${API_BASE}/requests/my`, {
    headers: { Authorization: `Bearer ${token}` },
  });

  if (!res.ok) {
    throw new Error("Failed to fetch requests");
  }

  return res.json();
}

export async function fetchAllRequests(token: string) {
  const res = await fetch(`${API_BASE}/requests`, {
    headers: { Authorization: `Bearer ${token}` },
  });

  if (!res.ok) {
    throw new Error("Failed to fetch all requests");
  }

  return res.json();
}

export async function fetchServices(token: string) {
  const res = await fetch(`${API_BASE}/resources/services`, {
    headers: { Authorization: `Bearer ${token}` },
  });

  if (!res.ok) {
    throw new Error("Failed to fetch services");
  }

  return res.json();
}

export async function fetchStudentProfile(token: string): Promise<StudentProfile> {
  const res = await fetch(`${API_BASE}/resources/student/profile`, {
    headers: { Authorization: `Bearer ${token}` },
  });

  if (!res.ok) {
    throw new Error("Failed to fetch student profile");
  }

  return res.json();
}

export async function fetchRequestDetails(token: string, requestId: number): Promise<RequestDetail> {
  const res = await fetch(`${API_BASE}/requests/${requestId}/details`, {
    headers: { Authorization: `Bearer ${token}` },
  });

  if (!res.ok) {
    throw new Error("Failed to fetch request details");
  }

  return res.json();
}

export async function uploadPaymentProof(token: string, requestId: number, paymentProofUrl: string) {
  const res = await fetch(`${API_BASE}/requests/${requestId}/payment-proof`, {
    method: "POST",
    headers: {
      Authorization: `Bearer ${token}`,
      "Content-Type": "application/json",
    },
    body: JSON.stringify({ payment_proof_url: paymentProofUrl }),
  });

  if (!res.ok) {
    const body = await res.json().catch(() => ({}));
    throw new Error(body?.detail || "Failed to upload payment proof");
  }

  return res.json();
}

export async function createRequest(token: string, type: string, notes: string) {
  const res = await fetch(`${API_BASE}/requests`, {
    method: "POST",
    headers: {
      Authorization: `Bearer ${token}`,
      "Content-Type": "application/json",
    },
    body: JSON.stringify({ type, notes }),
  });

  if (!res.ok) {
    const body = await res.json().catch(() => ({}));
    throw new Error(body?.detail || "Failed to create request");
  }

  return res.json();
}

export async function approveRequest(token: string, requestId: number) {
  const res = await fetch(`${API_BASE}/requests/${requestId}/approve`, {
    method: "POST",
    headers: {
      Authorization: `Bearer ${token}`,
    },
  });

  if (!res.ok) {
    const body = await res.json().catch(() => ({}));
    throw new Error(body?.detail || "Failed to approve request");
  }

  return res.json();
}

export async function denyRequest(token: string, requestId: number) {
  const res = await fetch(`${API_BASE}/requests/${requestId}/deny`, {
    method: "POST",
    headers: {
      Authorization: `Bearer ${token}`,
    },
  });

  if (!res.ok) {
    const body = await res.json().catch(() => ({}));
    throw new Error(body?.detail || "Failed to deny request");
  }

  return res.json();
}

export async function fulfillRequest(token: string, requestId: number) {
  const res = await fetch(`${API_BASE}/requests/${requestId}/fulfill`, {
    method: "POST",
    headers: {
      Authorization: `Bearer ${token}`,
    },
  });

  if (!res.ok) {
    const body = await res.json().catch(() => ({}));
    throw new Error(body?.detail || "Failed to fulfill request");
  }

  return res.json();
}
