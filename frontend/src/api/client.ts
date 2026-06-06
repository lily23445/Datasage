import type { AnalyzeResponse, ChatMessage, ChatSession, DatasetInfo, User } from "../types";

const BASE = import.meta.env.VITE_API_URL || "/api";

function getToken(): string | null {
  return localStorage.getItem("datasage_token");
}

function authHeaders(): HeadersInit {
  const token = getToken();
  return token ? { Authorization: `Bearer ${token}` } : {};
}

async function request<T>(path: string, options: RequestInit = {}): Promise<T> {
  const res = await fetch(`${BASE}${path}`, {
    ...options,
    headers: {
      ...authHeaders(),
      ...options.headers,
    },
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({}));
    throw new Error(err.detail || `Request failed (${res.status})`);
  }
  return res.json();
}

export async function googleLogin(credential: string): Promise<{ access_token: string; user: User }> {
  return request("/auth/google", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ credential }),
  });
}

export async function fetchMe(): Promise<User | null> {
  try {
    return await request<User | null>("/auth/me");
  } catch {
    return null;
  }
}

export async function fetchDatasets(): Promise<DatasetInfo[]> {
  return request("/datasets");
}

export async function fetchDataset(id: string): Promise<DatasetInfo> {
  return request(`/datasets/${id}`);
}

export async function uploadDataset(file: File): Promise<DatasetInfo> {
  const form = new FormData();
  form.append("file", file);
  const res = await fetch(`${BASE}/datasets/upload`, {
    method: "POST",
    headers: authHeaders(),
    body: form,
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({}));
    throw new Error(err.detail || "Upload failed");
  }
  return res.json();
}

export async function analyzeDataset(
  id: string,
  question: string,
  sessionId?: string | null
): Promise<AnalyzeResponse> {
  return request(`/datasets/${id}/analyze`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ question, session_id: sessionId }),
  });
}

export async function deleteDataset(id: string): Promise<void> {
  await request(`/datasets/${id}`, { method: "DELETE" });
}

export async function fetchChatSessions(datasetId: string): Promise<ChatSession[]> {
  return request(`/chat/sessions/${datasetId}`);
}

export async function fetchChatMessages(sessionId: string): Promise<ChatMessage[]> {
  return request(`/chat/sessions/${sessionId}/messages`);
}

export function saveToken(token: string) {
  localStorage.setItem("datasage_token", token);
}

export function clearToken() {
  localStorage.removeItem("datasage_token");
}
