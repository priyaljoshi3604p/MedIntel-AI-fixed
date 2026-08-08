import { ClipboardCheck, ShieldAlert } from 'lucide-react';

export default function RecommendationCard({ recommendations, disclaimer }) {
  if (!recommendations || recommendations.length === 0) return null;
  return (
    <div className="card">
      <h3 className="flex items-center gap-2 text-sm font-semibold text-slate-200 mb-3">
        <ClipboardCheck size={16} className="text-brand-cyan" />
        Recommendations
      </h3>
      <ul className="space-y-2">
        {recommendations.map((rec, i) => (
          <li key={i} className="flex gap-2.5 text-sm text-slate-300">
            <span className="mt-1.5 h-1.5 w-1.5 rounded-full bg-brand-cyan shrink-0" />
            {rec}
          </li>
        ))}
      </ul>
      {disclaimer && (
        <div className="mt-4 flex items-start gap-2 rounded-xl border border-status-medium/20 bg-status-medium/[0.06] px-3.5 py-3">
          <ShieldAlert size={15} className="text-status-medium shrink-0 mt-0.5" />
          <p className="text-xs text-slate-400 leading-relaxed">{disclaimer}</p>
        </div>
      )}
    </div>
  );
}
