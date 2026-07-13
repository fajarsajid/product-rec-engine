const BASE_URL = import.meta.env.VITE_API_BASE_URL || "http://localhost:8000";

async function request(path) {
  const res = await fetch(`${BASE_URL}${path}`);
  if (!res.ok) {
    throw new Error(`Request failed: ${path} (${res.status})`);
  }
  return res.json();
}

export const api = {
  getProducts: () => request("/products"),
  getUsers: () => request("/users"),
  getRecommendations: (userId, strategy = "llm", n = 4) =>
    request(`/recommendations/${userId}?strategy=${strategy}&n=${n}`),
  getCacheStats: () => request("/cache-stats"),
  getSimulation: () => request("/simulation"),
};
