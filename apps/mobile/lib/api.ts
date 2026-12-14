const API_URL = process.env.EXPO_PUBLIC_API_URL || "http://localhost:8000";

export async function fetchMatches(page = 1, pageSize = 20) {
  const r = await fetch(`${API_URL}/api/v1/matches?page=${page}&page_size=${pageSize}`);
  if (!r.ok) throw new Error("Failed to load matches");
  return r.json();
}

export async function fetchHealth() {
  const r = await fetch(`${API_URL}/health`);
  if (!r.ok) throw new Error("API offline");
  return r.json();
}
