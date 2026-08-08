// Central place for triage-level -> visual mapping so every component
// (badges, risk meter, charts, timeline) stays in sync.
export const LEVELS = ['Low', 'Medium', 'High', 'Emergency'];

export const LEVEL_META = {
  Low: { badge: 'badge-low', hex: '#34d399', label: 'Low' },
  Medium: { badge: 'badge-medium', hex: '#fbbf24', label: 'Medium' },
  High: { badge: 'badge-high', hex: '#fb923c', label: 'High' },
  Emergency: { badge: 'badge-emergency', hex: '#fb7185', label: 'Emergency' },
};

export function levelMeta(level) {
  return LEVEL_META[level] || { badge: 'badge-low', hex: '#64748b', label: level || 'Unknown' };
}

export function formatDate(value) {
  try {
    return new Date(value).toLocaleString(undefined, {
      month: 'short',
      day: 'numeric',
      hour: '2-digit',
      minute: '2-digit',
    });
  } catch {
    return value;
  }
}
