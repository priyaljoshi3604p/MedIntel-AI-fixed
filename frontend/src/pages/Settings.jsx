import { useEffect, useState } from 'react';
import { KeyRound, Server, Wifi, WifiOff, ShieldCheck } from 'lucide-react';
import { healthCheck } from '../services/api';

export default function Settings() {
  const [health, setHealth] = useState(null);
  const [error, setError] = useState('');

  useEffect(() => {
    healthCheck().then(setHealth).catch((e) => setError(e.message));
  }, []);

  return (
    <div className="space-y-6 max-w-2xl">
      <div>
        <h1 className="text-2xl font-extrabold text-white tracking-tight">Settings</h1>
        <p className="text-slate-400 mt-1">Connection status and environment details.</p>
      </div>

      <div className="card">
        <h3 className="flex items-center gap-2 text-sm font-semibold text-slate-200 mb-4">
          <Server size={16} className="text-brand-cyan" /> Backend connection
        </h3>
        {error && (
          <div className="flex items-center gap-2.5 rounded-xl border border-status-emergency/25 bg-status-emergency/10 px-3.5 py-3 text-sm text-status-emergency mb-3">
            <WifiOff size={16} /> Could not reach backend: {error}
          </div>
        )}
        {health && (
          <div className="space-y-3">
            <div className="flex items-center gap-2.5">
              <Wifi size={16} className="text-status-low" />
              <span className="badge-low">{health.status}</span>
            </div>
            <div className="flex items-center gap-2.5 text-sm text-slate-400">
              <KeyRound size={15} className={health.gemini_configured ? 'text-status-low' : 'text-status-medium'} />
              Gemini API configured: {health.gemini_configured ? 'Yes' : 'No — set GEMINI_API_KEY in backend/.env'}
            </div>
          </div>
        )}
      </div>

      <div className="card">
        <h3 className="flex items-center gap-2 text-sm font-semibold text-slate-200 mb-3">
          <ShieldCheck size={16} className="text-brand-cyan" /> API base URL
        </h3>
        <p className="text-sm text-slate-400 font-mono bg-white/[0.03] border border-white/[0.06] rounded-lg px-3 py-2 inline-block">
          {import.meta.env.VITE_API_BASE_URL || '/api (proxied to http://localhost:8000 in dev)'}
        </p>
      </div>

      <div className="card">
        <h3 className="text-sm font-semibold text-slate-200 mb-2">About</h3>
        <p className="text-sm text-slate-400 leading-relaxed">
          MedIntel AI is a decision-support tool only. It does not replace licensed clinical judgment
          and should never be used as the sole basis for diagnosis or treatment.
        </p>
      </div>
    </div>
  );
}
