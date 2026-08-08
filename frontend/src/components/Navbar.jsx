import { Link, useLocation } from 'react-router-dom';
import { Wifi, WifiOff, Loader2 } from 'lucide-react';

const TITLES = {
  '/': 'Dashboard',
  '/analyze': 'Analyze a case',
  '/reports': 'Reports',
  '/settings': 'Settings',
};

export default function Navbar({ backendStatus }) {
  const { pathname } = useLocation();
  const title = TITLES[pathname] || 'MedIntel AI';

  const statusConfig = {
    online: { icon: Wifi, text: 'Backend online', cls: 'text-status-low bg-status-low/10 border-status-low/25' },
    offline: { icon: WifiOff, text: 'Backend offline', cls: 'text-status-emergency bg-status-emergency/10 border-status-emergency/25' },
    'checking...': { icon: Loader2, text: 'Connecting…', cls: 'text-slate-400 bg-white/5 border-white/10' },
  }[backendStatus] || { icon: Loader2, text: backendStatus, cls: 'text-slate-400 bg-white/5 border-white/10' };

  const StatusIcon = statusConfig.icon;

  return (
    <header className="sticky top-0 z-30 flex items-center justify-between gap-4 h-16 px-4 md:px-8 border-b border-white/[0.06] bg-base-950/70 backdrop-blur-xl">
      <div className="flex items-center gap-3 min-w-0">
        <Link to="/" className="md:hidden font-extrabold text-white text-sm whitespace-nowrap">
          MedIntel <span className="gradient-text">AI</span>
        </Link>
        <h1 className="hidden md:block text-base font-semibold text-slate-100 truncate">{title}</h1>
      </div>

      <div className={`flex items-center gap-1.5 rounded-full border px-3 py-1.5 text-xs font-medium ${statusConfig.cls}`}>
        <StatusIcon size={13} className={backendStatus === 'checking...' ? 'animate-spin' : ''} />
        <span className="hidden sm:inline">{statusConfig.text}</span>
      </div>
    </header>
  );
}
