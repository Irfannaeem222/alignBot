const API_BASE = '/api'

async function request(path, options = {}) {
  const res = await fetch(`${API_BASE}${path}`, {
    headers: { 'Content-Type': 'application/json', ...options.headers },
    ...options,
  })
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }))
    throw new Error(err.detail || 'Request failed')
  }
  return res.json()
}

export const api = {
  health: () => request('/health'),
  submitPosition: (data) =>
    request('/positions', { method: 'POST', body: JSON.stringify(data) }),
  getConflicts: (params = {}) => {
    const qs = new URLSearchParams(params).toString()
    return request(`/conflicts${qs ? `?${qs}` : ''}`)
  },
  getConflict: (id) => request(`/conflicts/${id}`),
  getEscalated: () => request('/escalated'),
  proposeSuggestion: (id, data) =>
    request(`/conflicts/${id}/suggestions`, {
      method: 'POST',
      body: JSON.stringify(data),
    }),
  chooseResolution: (id, data) =>
    request(`/conflicts/${id}/choose`, {
      method: 'POST',
      body: JSON.stringify(data),
    }),
  agree: (id, data) =>
    request(`/conflicts/${id}/agree`, {
      method: 'POST',
      body: JSON.stringify(data),
    }),
  disagree: (id, data) =>
    request(`/conflicts/${id}/disagree`, {
      method: 'POST',
      body: JSON.stringify(data),
    }),
  decide: (id, data) =>
    request(`/conflicts/${id}/decide`, {
      method: 'POST',
      body: JSON.stringify(data),
    }),
  getEvaluation: () => request('/evaluation/report'),
}
