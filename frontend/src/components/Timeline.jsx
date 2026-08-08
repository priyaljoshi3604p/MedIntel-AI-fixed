import { Link } from 'react-router-dom';
import { ClipboardList } from 'lucide-react';
import { levelMeta, formatDate } from '../lib/status';

export default function Timeline({ reports }) {
  if (!reports || reports.length === 0) {
    return (
      <div className="flex flex-col items-center justify-center gap-2 py-10 text-center">
        <ClipboardList size={28} className="text-slate-600" />
        <p className="text-sm text-slate-500">No reports yet — run an analysis to see it appear here.</p>
        <Link to="/analyze" className="btn-secondary mt-2 !py-1.5 !px-4 text-xs">Start an analysis</Link>
      </div>
    );
  }
  return (
    <ul className="divide-y divide-white/[0.06]">
      {reports.map((r) => {
        const meta = levelMeta(r.triage_level);
        return (
          <li key={r.id} className="flex items-center justify-between gap-3 py-3">
            <div className="min-w-0">
              <p className="text-sm font-medium text-slate-100 truncate">{r.patient_name || 'Unnamed patient'}</p>
              <p className="text-xs text-slate-500">{formatDate(r.created_at)}</p>
            </div>
            <span className={meta.badge}>{meta.label}</span>
          </li>
        );
      })}
    </ul>
  );
}
