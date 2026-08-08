import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { motion } from 'framer-motion';
import { PieChart, Pie, Cell, ResponsiveContainer, Tooltip } from 'recharts';
import { ArrowRight, Wifi, WifiOff, Sparkles, FileStack } from 'lucide-react';
import Timeline from '../components/Timeline';
import { getReports, healthCheck } from '../services/api';
import { LEVELS, levelMeta } from '../lib/status';

export default function Dashboard() {
  const [reports, setReports] = useState([]);
  const [health, setHealth] = useState(null);
  const [error, setError] = useState('');

  useEffect(() => {
    getReports().then((res) => setReports(res.reports)).catch((e) => setError(e.message));
    healthCheck().then(setHealth).catch(() => setHealth(null));
  }, []);

  const counts = reports.reduce((acc, r) => {
    acc[r.triage_level] = (acc[r.triage_level] || 0) + 1;
    return acc;
  }, {});
  const total = reports.length;
  const chartData = LEVELS.map((level) => ({ name: level, value: counts[level] || 0, hex: levelMeta(level).hex }))
    .filter((d) => d.value > 0);

  return (
    <div className="space-y-6">
      {/* Hero */}
      <motion.div
        initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: 0.35 }}
        className="card relative overflow-hidden"
      >
        <div className="absolute -top-24 -right-24 h-64 w-64 rounded-full bg-brand-violet/20 blur-3xl" />
        <div className="absolute -bottom-24 -left-16 h-56 w-56 rounded-full bg-brand-cyan/15 blur-3xl" />
        <div className="relative flex flex-col md:flex-row md:items-center justify-between gap-5">
          <div>
            <p className="label-sm mb-2 flex items-center gap-1.5"><Sparkles size={13} className="text-brand-cyan" /> Clinical intelligence console</p>
            <h1 className="text-2xl md:text-3xl font-extrabold text-white tracking-tight">Welcome back, clinician.</h1>
            <p className="text-slate-400 mt-1.5 max-w-lg">Review recent triage activity, or start a new multimodal analysis using vitals, symptoms, and attachments.</p>
          </div>
          <Link to="/analyze" className="btn-primary shrink-0 w-fit">
            New analysis <ArrowRight size={16} />
          </Link>
        </div>
      </motion.div>

      {error && (
        <div className="rounded-xl border border-status-emergency/25 bg-status-emergency/10 px-4 py-3 text-sm text-status-emergency">
          {error}
        </div>
      )}

      {/* Stat row */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-5">
        <div className="card">
          <p className="label-sm mb-3">Backend status</p>
          {health ? (
            <div className="flex items-center gap-2.5">
              <div className="h-9 w-9 rounded-full grid place-items-center bg-status-low/10 border border-status-low/25">
                <Wifi size={16} className="text-status-low" />
              </div>
              <div>
                <p className="text-sm font-semibold text-slate-100">Online</p>
                <p className="text-xs text-slate-500">Gemini: {health.gemini_configured ? 'configured' : 'not configured'}</p>
              </div>
            </div>
          ) : (
            <div className="flex items-center gap-2.5">
              <div className="h-9 w-9 rounded-full grid place-items-center bg-status-emergency/10 border border-status-emergency/25">
                <WifiOff size={16} className="text-status-emergency" />
              </div>
              <p className="text-sm font-semibold text-slate-100">Offline</p>
            </div>
          )}
        </div>

        <div className="card">
          <p className="label-sm mb-3">Total analyses</p>
          <div className="flex items-center gap-2.5">
            <div className="h-9 w-9 rounded-full grid place-items-center bg-brand-violet/10 border border-brand-violet/25">
              <FileStack size={16} className="text-brand-violet" />
            </div>
            <p className="text-2xl font-extrabold text-white">{total}</p>
          </div>
        </div>

        <div className="card md:row-span-2">
          <p className="label-sm mb-2">Triage distribution</p>
          {total === 0 ? (
            <p className="text-sm text-slate-500 py-8 text-center">No data yet.</p>
          ) : (
            <div className="flex items-center gap-4">
              <div className="h-32 w-32 shrink-0">
                <ResponsiveContainer width="100%" height="100%">
                  <PieChart>
                    <Pie data={chartData} dataKey="value" nameKey="name" innerRadius={38} outerRadius={58} paddingAngle={3} stroke="none">
                      {chartData.map((d) => <Cell key={d.name} fill={d.hex} />)}
                    </Pie>
                    <Tooltip contentStyle={{ background: '#111827', border: '1px solid rgba(255,255,255,0.1)', borderRadius: 10, fontSize: 12 }} />
                  </PieChart>
                </ResponsiveContainer>
              </div>
              <ul className="space-y-1.5">
                {LEVELS.map((level) => (
                  <li key={level} className="flex items-center gap-2 text-xs text-slate-400">
                    <span className="h-2 w-2 rounded-full" style={{ background: levelMeta(level).hex }} />
                    {level} <span className="text-slate-200 font-semibold ml-auto">{counts[level] || 0}</span>
                  </li>
                ))}
              </ul>
            </div>
          )}
        </div>

        <div className="card md:col-span-2">
          <p className="label-sm mb-3">Recent reports</p>
          <Timeline reports={reports.slice(0, 6)} />
        </div>
      </div>
    </div>
  );
}
