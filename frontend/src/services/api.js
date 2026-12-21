
const API_BASE_URL = "http://127.0.0.1:8001";

async function request(endpoint, options = {}) {
  const response = await fetch(`${API_BASE_URL}${endpoint}`, {
    headers: {
      "Content-Type": "application/json",
      ...options.headers,
    },
    ...options,
  });

  if (!response.ok) {
    let message = `API Error: ${response.status}`;

    try {
      const error = await response.json();
      message =
        typeof error.detail === "string"
          ? error.detail
          : JSON.stringify(error.detail || error);
    } catch {
      // Keep the default error message.
    }

    throw new Error(message);
  }

  return response.json();
}

export const api = {
  health: () => request("/api/health"),

  getDashboard: () => request("/api/dashboard"),

  getHistory: (limit = 100) =>
    request(`/api/history?limit=${limit}`),

  getAlerts: (limit = 100) =>
    request(`/api/alerts?limit=${limit}`),

  getMetrics: () => request("/api/metrics"),

  predict: (history) =>
    request("/api/predict", {
      method: "POST",
      body: JSON.stringify({ history }),
    }),

  simulate: (count = 14, base_inlet = 25, trend = 0.04) =>
    request("/api/simulate", {
      method: "POST",
      body: JSON.stringify({ count, base_inlet, trend }),
    }),

  acknowledgeAlert: (alertId) =>
    request(`/api/alerts/${alertId}/acknowledge`, {
      method: "POST",
    }),
};

export default api;
