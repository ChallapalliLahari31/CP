const API_BASE = import.meta.env.VITE_API_URL || '';

async function request(path, options = {}) {
  const response = await fetch(`${API_BASE}${path}`, {
    headers: { 'Content-Type': 'application/json', ...options.headers },
    ...options,
  });
  if (!response.ok) {
    const error = await response.json().catch(() => ({ detail: response.statusText }));
    throw new Error(error.detail || 'Request failed');
  }
  return response.json();
}

export const api = {
  getHealth: () => request('/api/health'),
  getMetrics: () => request('/api/metrics'),
  getPrediction: () => request('/api/prediction'),
  getRecommendation: () => request('/api/scaling/recommendation'),
  applyScaling: (targetReplicas) =>
    request('/api/scaling/apply', {
      method: 'POST',
      body: JSON.stringify({ target_replicas: targetReplicas ?? null }),
    }),
  getScalingHistory: () => request('/api/scaling/history'),
  getModelStatus: () => request('/api/model/status'),
  getSystemStatus: () => request('/api/system/status'),
  getChartData: () => request('/api/charts/data'),
  getHpaComparison: () => request('/api/comparison/hpa'),
  simulateSpike: (factor = 2) =>
    request(`/api/demo/simulate-spike?factor=${factor}`, { method: 'POST' }),
};
