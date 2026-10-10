import type { CourtCase } from "./types";

export interface ActiveModels {
  prosecutor: string;
  defence: string;
  cross_examiner: string;
  judge: string;
}

const API_ORIGIN = (import.meta.env.VITE_API_URL ?? "").replace(/\/$/, "");
const API_ROOT = `${API_ORIGIN}/api/v1`;

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${API_ROOT}${path}`, {
    ...init,
    headers: { "Content-Type": "application/json", ...init?.headers },
  });
  if (!response.ok) {
    const payload = await response.json().catch(() => null);
    throw new Error(payload?.detail ?? payload?.message ?? `Request failed (${response.status})`);
  }
  return response.json() as Promise<T>;
}

export const api = {
  health: async () => {
    const response = await fetch(`${API_ORIGIN}/health`);
    if (!response.ok) throw new Error("Backend is unavailable");
    return response.json() as Promise<{ status: string }>;
  },
  models: async () => {
    const response = await fetch(`${API_ORIGIN}/models`);
    if (!response.ok) throw new Error("Model configuration is unavailable");
    return response.json() as Promise<ActiveModels>;
  },
  createCase: (question: string, maxRounds: number) =>
    request<CourtCase>("/cases", {
      method: "POST",
      body: JSON.stringify({ question, max_rounds: maxRounds }),
    }),
  getCase: (id: string) => request<CourtCase>(`/cases/${id}`),
  startCase: (id: string) => request<CourtCase>(`/cases/${id}/proceedings`, { method: "POST" }),
  cancelCase: (id: string) => request<CourtCase>(`/cases/${id}/cancel`, { method: "POST" }),
  eventUrl: (id: string) => `${API_ROOT}/cases/${id}/events`,
};
