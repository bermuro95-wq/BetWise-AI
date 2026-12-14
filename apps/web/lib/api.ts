const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000";

export async function fetchHealth() {
  const r = await fetch(`${API_URL}/health`, { next: { revalidate: 30 } });
  if (!r.ok) throw new Error("API health check failed");
  return r.json();
}

export async function fetchMatches(params: Record<string, string | number> = {}) {
  const q = new URLSearchParams();
  Object.entries(params).forEach(([k, v]) => q.set(k, String(v)));
  const r = await fetch(`${API_URL}/api/v1/matches?${q}`, { next: { revalidate: 60 } });
  if (!r.ok) throw new Error("Failed to load matches");
  return r.json();
}

export async function fetchMatch(id: string) {
  const r = await fetch(`${API_URL}/api/v1/matches/${id}`, { cache: "no-store" });
  if (!r.ok) throw new Error("Match not found");
  return r.json();
}

export async function fetchPrediction(id: string) {
  const r = await fetch(`${API_URL}/api/v1/predictions/${id}`, { cache: "no-store" });
  if (!r.ok) throw new Error("Prediction unavailable");
  return r.json();
}

export async function fetchCompetitions() {
  const r = await fetch(`${API_URL}/api/v1/competitions`, { next: { revalidate: 300 } });
  if (!r.ok) throw new Error("Failed to load competitions");
  return r.json();
}

export { API_URL };
