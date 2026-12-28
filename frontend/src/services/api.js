const API_BASE_URL = process.env.REACT_APP_API_URL || "http://127.0.0.1:8000";

function getAuthHeaders() {
  const token = localStorage.getItem("taskflow_token");
  const headers = { "Content-Type": "application/json" };
  if (token) {
    headers.Authorization = `Bearer ${token}`;
  }
  return headers;
}

async function request(path, options = {}) {
  const response = await fetch(`${API_BASE_URL}${path}`, {
    ...options,
    headers: {
      ...getAuthHeaders(),
      ...(options.headers || {}),
    },
  });

  const data = await response.json().catch(() => ({}));
  if (!response.ok) {
    throw new Error(data.detail || `Request failed with status ${response.status}`);
  }
  return data;
}

export const api = {
  health: () => request("/health"),

  // Auth
  register: (payload) =>
    request("/api/auth/register", { method: "POST", body: JSON.stringify(payload) }),
  login: (payload) =>
    request("/api/auth/login", { method: "POST", body: JSON.stringify(payload) }),
  me: () => request("/api/auth/me"),

  // Dashboard
  getDashboardStats: () => request("/api/dashboard/stats"),

  // Tasks
  getTasks: (params = {}) => {
    const query = new URLSearchParams();
    Object.entries(params).forEach(([k, v]) => {
      if (v) query.set(k, v);
    });
    const qs = query.toString();
    return request(`/api/tasks${qs ? `?${qs}` : ""}`);
  },
  getTask: (id) => request(`/api/tasks/${id}`),
  createTask: (payload) =>
    request("/api/tasks", { method: "POST", body: JSON.stringify(payload) }),
  updateTask: (id, payload) =>
    request(`/api/tasks/${id}`, { method: "PUT", body: JSON.stringify(payload) }),
  deleteTask: (id) => request(`/api/tasks/${id}`, { method: "DELETE" }),
  completeTask: (id) => request(`/api/tasks/${id}/complete`, { method: "PATCH" }),

  // AI Assistant
  aiBreakdown: (payload) =>
    request("/api/ai/breakdown", { method: "POST", body: JSON.stringify(payload) }),
  aiSummarize: (payload = { include_completed: false }) =>
    request("/api/ai/summarize", { method: "POST", body: JSON.stringify(payload) }),
};
