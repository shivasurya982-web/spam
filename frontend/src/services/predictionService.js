const API_BASE = import.meta.env.VITE_API_BASE_URL || '';

async function requestJson(path, options = {}) {
  let response;
  try {
    response = await fetch(`${API_BASE}${path}`, {
      headers: {
        'Content-Type': 'application/json',
        ...(options.headers || {}),
      },
      ...options,
    });
  } catch {
    throw new Error(
      'Cannot reach the backend API. Start it from the project root with: python -m backend.app'
    );
  }

  let data = null;
  try {
    data = await response.json();
  } catch {
    data = null;
  }

  if (!response.ok) {
    let message = data?.error;
    if (!message) {
      message =
        response.status >= 500
          ? 'Backend API is offline (port 5000). Start it from the project root with: python -m backend.app'
          : `Request failed with HTTP ${response.status}`;
    }
    const err = new Error(message);
    err.status = response.status;
    err.payload = data;
    throw err;
  }

  return data;
}

export function checkHealth() {
  return requestJson('/api/health');
}

export function predictEmail({ subject = '', body = '', text = '' }) {
  return requestJson('/api/predict', {
    method: 'POST',
    body: JSON.stringify({ subject, body, text }),
  });
}

export async function predictEmlFile(file) {
  const formData = new FormData();
  formData.append('file', file);

  let response;
  try {
    response = await fetch(`${API_BASE}/api/predict-eml`, {
      method: 'POST',
      body: formData,
    });
  } catch {
    throw new Error('Cannot reach the backend API.');
  }

  const data = await response.json().catch(() => null);
  if (!response.ok) {
    throw new Error(data?.error || `Upload failed with HTTP ${response.status}`);
  }
  return data;
}

export function fetchMetrics() {
  return requestJson('/api/metrics');
}

export function fetchModelInfo() {
  return requestJson('/api/model-info');
}
