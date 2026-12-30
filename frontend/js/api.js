// All calls to the backend go through this file.
const USE_SAMPLE_DATA = true; // set to false when Sufian's API is running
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
