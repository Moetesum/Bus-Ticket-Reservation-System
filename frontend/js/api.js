// All calls to the backend go through this file.
const USE_SAMPLE_DATA = false; // search now uses the real API
const API_BASE = "";          // e.g. "http://127.0.0.1:5000" if Flask runs separately

async function apiGet(path, params) {
  const query = params ? `?${new URLSearchParams(params)}` : "";
  const response = await fetch(`${API_BASE}${path}${query}`);
  const body = await response.json().catch(() => null);
  if (!response.ok || !body?.success) {
    throw new Error(body?.error?.message || "The server could not complete the request.");
  }
  return body.data;
}

async function apiPost(path, data = {}) {
  const response = await fetch(`${API_BASE}${path}`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(data),
  });
  const body = await response.json().catch(() => null);
  if (!response.ok || !body?.success) {
    throw new Error(body?.error?.message || "The server could not complete the request.");
  }
  return body.data;
}
