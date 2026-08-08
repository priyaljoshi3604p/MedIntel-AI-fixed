// Central API client. Every backend call goes through here so there is a
// single place that knows the base URL and error handling.
//
// Fixes vs. the original version: the old file only had healthCheck() and
// called '/api/health' directly with no base-URL concept and no other
// endpoints - none of the pages could actually reach the backend.
const BASE_URL = import.meta.env.VITE_API_BASE_URL || '/api';

async function request(path, options = {}) {
  const res = await fetch(`${BASE_URL}${path}`, {
    headers: options.body instanceof FormData ? undefined : { 'Content-Type': 'application/json' },
    ...options,
  });

  if (!res.ok) {
    let detail = res.statusText;
    try {
      const data = await res.json();
      detail = data.detail || JSON.stringify(data);
    } catch {
      // response wasn't JSON - keep statusText
    }
    throw new Error(detail || `Request failed with status ${res.status}`);
  }

  const contentType = res.headers.get('content-type') || '';
  return contentType.includes('application/json') ? res.json() : res;
}

export function healthCheck() {
  return request('/health');
}

export function uploadFile(file) {
  const formData = new FormData();
  formData.append('file', file);
  return request('/upload', { method: 'POST', body: formData });
}

export function analyzeCase({ patient, vitals, symptoms, uploadIds }) {
  return request('/analyze', {
    method: 'POST',
    body: JSON.stringify({
      patient,
      vitals,
      symptoms,
      upload_ids: uploadIds || [],
    }),
  });
}

export function getReports() {
  return request('/reports');
}

export function getReport(reportId) {
  return request(`/reports/${reportId}`);
}

export function getReportPdfUrl(reportId) {
  return `${BASE_URL}/reports/${reportId}/pdf`;
}
