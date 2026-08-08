import { useEffect, useState } from 'react';
import { motion } from 'framer-motion';
import { Download, FileSearch, ListChecks } from 'lucide-react';
import RiskMeter from '../components/RiskMeter';
import RecommendationCard from '../components/RecommendationCard';
import { getReport, getReportPdfUrl, getReports } from '../services/api';
import { levelMeta, formatDate } from '../lib/status';

export default function Reports() {
  const [reports, setReports] = useState([]);
  const [selected, setSelected] = useState(null);
  const [selectedId, setSelectedId] = useState(null);
  const [error, setError] = useState('');

  useEffect(() => {
    getReports().then((res) => setReports(res.reports)).catch((e) => setError(e.message));
  }, []);

  const openReport = async (id) => {
    setError('');
    setSelectedId(id);
    try {
      const full = await getReport(id);
      setSelected(full);
    } catch (e) {
      setError(e.message);
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-extrabold text-white tracking-tight">Reports</h1>
        <p className="text-slate-400 mt-1">Browse and revisit every analysis that's been run.</p>
      </div>

      {error && (
        <div className="rounded-xl border border-status-emergency/25 bg-status-emergency/10 px-4 py-3 text-sm text-status-emergency">{error}</div>
      )}

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="card lg:col-span-1 h-fit">
          <h3 className="text-sm font-semibold text-slate-200 mb-3">All reports</h3>
          {reports.length === 0 && <p className="text-sm text-slate-500 py-6 text-center">No reports yet.</p>}
          <ul className="space-y-1.5">
            {reports.map((r) => {
              const meta = levelMeta(r.triage_level);
              const active = selectedId === r.id;
              return (
                <li key={r.id}>
                  <button
                    onClick={() => openReport(r.id)}
                    className={`w-full flex items-center justify-between gap-3 rounded-xl px-3.5 py-2.5 text-left transition-colors border
                      ${active ? 'bg-white/[0.06] border-white/15' : 'border-transparent hover:bg-white/[0.03]'}`}
                  >
                    <span className="min-w-0">
                      <p className="text-sm font-medium text-slate-100 truncate">{r.patient_name || 'Unnamed patient'}</p>
                      <p className="text-xs text-slate-500">{formatDate(r.created_at)}</p>
                    </span>
                    <span className={meta.badge}>{meta.label}</span>
                  </button>
                </li>
              );
            })}
          </ul>
        </div>

        <div className="lg:col-span-2 space-y-6">
          {selected ? (
            <motion.div key={selected.report_id} initial={{ opacity: 0, y: 8 }} animate={{ opacity: 1, y: 0 }} className="space-y-6">
              <div className="card">
                <h3 className="text-sm font-semibold text-slate-200 mb-4">{selected.patient?.name || 'Unnamed patient'}</h3>
                <RiskMeter triageLevel={selected.triage_level} riskScore={selected.risk_score} />
              </div>

              <div className="card">
                <h3 className="flex items-center gap-2 text-sm font-semibold text-slate-200 mb-3">
                  <ListChecks size={16} className="text-brand-cyan" /> Findings
                </h3>
                <ul className="space-y-2">
                  {selected.findings.map((f, i) => (
                    <li key={i} className="flex gap-2.5 text-sm text-slate-300">
                      <span className="mt-1.5 h-1.5 w-1.5 rounded-full bg-brand-violet shrink-0" />{f}
                    </li>
                  ))}
                </ul>
              </div>

              <RecommendationCard recommendations={selected.recommendations} disclaimer={selected.disclaimer} />

              <a href={getReportPdfUrl(selected.report_id)} target="_blank" rel="noreferrer">
                <button className="btn-secondary">
                  <Download size={16} /> Download PDF
                </button>
              </a>
            </motion.div>
          ) : (
            <div className="card flex flex-col items-center justify-center text-center py-16 gap-2">
              <FileSearch size={24} className="text-slate-600" />
              <p className="text-sm text-slate-500">Select a report to view its details.</p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
