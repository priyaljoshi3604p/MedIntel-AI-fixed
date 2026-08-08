import { useEffect, useState } from 'react';
import { NavLink, Route, Routes, useLocation } from 'react-router-dom';
import { AnimatePresence, motion } from 'framer-motion';
import { LayoutDashboard, Stethoscope, FileText, Settings as SettingsIcon } from 'lucide-react';
import Navbar from './components/Navbar';
import Sidebar from './components/Sidebar';
import Dashboard from './pages/Dashboard';
import Analyze from './pages/Analyze';
import Reports from './pages/Reports';
import Settings from './pages/Settings';
import { healthCheck } from './services/api';

const mobileLinks = [
  { to: '/', label: 'Home', icon: LayoutDashboard, end: true },
  { to: '/analyze', label: 'Analyze', icon: Stethoscope },
  { to: '/reports', label: 'Reports', icon: FileText },
  { to: '/settings', label: 'Settings', icon: SettingsIcon },
];

function AnimatedRoutes() {
  const location = useLocation();
  return (
    <AnimatePresence mode="wait">
      <Routes location={location} key={location.pathname}>
        <Route path="/" element={<Page><Dashboard /></Page>} />
        <Route path="/analyze" element={<Page><Analyze /></Page>} />
        <Route path="/reports" element={<Page><Reports /></Page>} />
        <Route path="/settings" element={<Page><Settings /></Page>} />
      </Routes>
    </AnimatePresence>
  );
}

function Page({ children }) {
  return (
    <motion.div
      initial={{ opacity: 0, y: 8 }}
      animate={{ opacity: 1, y: 0 }}
      exit={{ opacity: 0, y: -8 }}
      transition={{ duration: 0.22, ease: 'easeOut' }}
    >
      {children}
    </motion.div>
  );
}

export default function App() {
  const [backendStatus, setBackendStatus] = useState('checking...');

  useEffect(() => {
    let cancelled = false;
    const check = () => {
      healthCheck()
        .then(() => !cancelled && setBackendStatus('online'))
        .catch(() => !cancelled && setBackendStatus('offline'));
    };
    check();
    const interval = setInterval(check, 15000);
    return () => { cancelled = true; clearInterval(interval); };
  }, []);

  return (
    <div className="flex min-h-screen bg-base-950">
      <Sidebar />
      <div className="flex-1 min-w-0 flex flex-col">
        <Navbar backendStatus={backendStatus} />
        <main className="flex-1 page-shell pb-24 md:pb-10">
          <AnimatedRoutes />
        </main>
      </div>

      {/* Mobile bottom nav */}
      <nav className="md:hidden fixed bottom-0 inset-x-0 z-40 border-t border-white/[0.08] bg-base-900/90 backdrop-blur-xl">
        <div className="grid grid-cols-4">
          {mobileLinks.map(({ to, label, icon: Icon, end }) => (
            <NavLink
              key={to}
              to={to}
              end={end}
              className={({ isActive }) =>
                `flex flex-col items-center justify-center gap-1 py-2.5 text-[11px] font-medium transition-colors ${
                  isActive ? 'text-brand-cyan' : 'text-slate-500'
                }`
              }
            >
              <Icon size={19} />
              {label}
            </NavLink>
          ))}
        </div>
      </nav>
    </div>
  );
}
