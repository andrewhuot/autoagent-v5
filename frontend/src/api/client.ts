const API_BASE = import.meta.env.VITE_API_URL
  ? `${import.meta.env.VITE_API_URL}/api`
  : '/api';

export const WS_BASE = import.meta.env.VITE_API_URL
  ? `${import.meta.env.VITE_API_URL.replace(/^http/, 'ws')}/ws`
  : `ws://${window.location.host}/ws`;

async function request<T>(url: string, options?: RequestInit): Promise<T> {
  const res = await fetch(url, {
    headers: { 'Content-Type': 'application/json' },
    ...options,
  });
  if (!res.ok) {
    throw new Error(`API error ${res.status}: ${res.statusText}`);
  }
  return res.json();
}

export const api = {
  // Trees
  getTrees: () => request<unknown[]>(`${API_BASE}/trees`),
  getTree: (id: string) => request<unknown>(`${API_BASE}/trees/${id}`),
  createTree: (data: Record<string, unknown>) =>
    request<unknown>(`${API_BASE}/trees`, {
      method: 'POST',
      body: JSON.stringify(data),
    }),

  // Experiments
  getExperiments: () => request<unknown[]>(`${API_BASE}/experiments`),
  createExperiment: (data: Record<string, unknown>) =>
    request<unknown>(`${API_BASE}/experiments`, {
      method: 'POST',
      body: JSON.stringify(data),
    }),
  startExperiment: (id: string) =>
    request<unknown>(`${API_BASE}/experiments/${id}/start`, { method: 'POST' }),
  getExperimentStatus: (id: string) =>
    request<unknown>(`${API_BASE}/experiments/${id}/status`),
  getCandidates: (id: string) =>
    request<unknown[]>(`${API_BASE}/experiments/${id}/candidates`),

  // Pareto
  getParetoFrontier: (expId: string) =>
    request<unknown>(`${API_BASE}/pareto/${expId}`),
  getHypervolume: (expId: string) =>
    request<unknown>(`${API_BASE}/pareto/${expId}/hypervolume`),

  // Dashboard
  getBriefing: () => request<unknown>(`${API_BASE}/dashboard/briefing`),
  getStats: () => request<unknown>(`${API_BASE}/dashboard/stats`),

  // Deployments
  getDeployments: () => request<unknown[]>(`${API_BASE}/deployments`),
  createDeployment: (data: Record<string, unknown>) =>
    request<unknown>(`${API_BASE}/deployments`, {
      method: 'POST',
      body: JSON.stringify(data),
    }),

  // Constraints
  getConstraintProfiles: () =>
    request<unknown[]>(`${API_BASE}/constraints/profiles`),
};
