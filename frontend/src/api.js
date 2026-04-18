const API_BASE = import.meta.env.VITE_API_BASE || 'http://localhost:8000/api'

async function checkResponse(response) {
  if (!response.ok) {
    const payload = await response.json().catch(() => null)
    const message = payload?.detail || response.statusText || 'API request failed'
    throw new Error(message)
  }
  return response.json()
}

export async function fetchQuote(symbol) {
  const response = await fetch(`${API_BASE}/market/quote?symbol=${encodeURIComponent(symbol)}`)
  return checkResponse(response)
}

export async function fetchHistory(symbol, interval = '1d', limit = 100) {
  const response = await fetch(`${API_BASE}/market/history?symbol=${encodeURIComponent(symbol)}&interval=${interval}&limit=${limit}`)
  return checkResponse(response)
}

export async function fetchSignal(symbol) {
  const response = await fetch(`${API_BASE}/analysis/signal?symbol=${encodeURIComponent(symbol)}`)
  return checkResponse(response)
}

export async function fetchIndicatorData(symbol, interval = '1d', limit = 100) {
  const response = await fetch(
    `${API_BASE}/analysis/indicators?symbol=${encodeURIComponent(symbol)}&interval=${encodeURIComponent(interval)}&limit=${limit}`
  )
  return checkResponse(response)
}

export async function calculateRisk(payload) {
  const response = await fetch(`${API_BASE}/risk/calc`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  })
  return checkResponse(response)
}

export async function fetchMT5(path) {
  const response = await fetch(`${API_BASE}/mt5/${path}`)
  return checkResponse(response)
}
