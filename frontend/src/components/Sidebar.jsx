import { NavLink } from 'react-router-dom';
import { LayoutDashboard, Stethoscope, FileText, Settings as SettingsIcon, Activity, ChevronLeft, ChevronRight } from 'lucide-react';
import { useState } from 'react';

const links = [
  { to: '/', label: 'Dashboard', icon: LayoutDashboard, end: true },
  { to: '/analyze', label: 'Analyze', icon: Stethoscope },
  { to: '/reports', label: 'Reports', icon: FileText },
  { to: '/settings', label: 'Settings', icon: SettingsIcon },
];

export default function Sidebar() {
  const [collapsed, setCollapsed] = useState(false);

  return (
    <aside
      className={`hidden md:flex flex-col shrink-0 border-r border-white/[0.06] bg-base-900/60 backdrop-blur-xl
        transition-all duration-300 ${collapsed ? 'w-[76px]' : 'w-64'}`}
    >
      <div className="flex items-center gap-2.5 h-16 px-4 border-b border-white/[0.06]">
        <div className="relative shrink-0">
          <div className="h-9 w-9 rounded-xl bg-gradient-to-br from-brand-cyan to-brand-violet grid place-items-center shadow-glow">
            <Activity size={18} className="text-base-950" strokeWidth={2.5} />
          </div>
        </div>
        {!collapsed && (
          <div className="leading-tight overflow-hidden">
            <p className="font-extrabold text-sm text-white tracking-tight whitespace-nowrap">MedIntel <span className="gradient-text">AI</span></p>
            <p className="text-[10px] text-slate-500 whitespace-nowrap">Clinical Intelligence</p>
          </div>
        )}
      </div>

      <nav className="flex-1 px-3 py-4 space-y-1">
        {links.map(({ to, label, icon: Icon, end }) => (
          <NavLink
            key={to}
            to={to}
            end={end}
            className={({ isActive }) =>
              `group relative flex items-center gap-3 rounded-xl px-3 py-2.5 text-sm font-medium transition-all duration-200
              ${isActive
                ? 'text-white bg-gradient-to-r from-white/[0.08] to-white/[0.02] border border-white/10'
                : 'text-slate-400 hover:text-slate-100 hover:bg-white/[0.04] border border-transparent'}`
            }
          >
            {({ isActive }) => (
              <>
                {isActive && (
                  <span className="absolute left-0 top-1.5 bottom-1.5 w-[3px] rounded-full bg-gradient-to-b from-brand-cyan to-brand-violet" />
                )}
                <Icon size={18} strokeWidth={2} className={isActive ? 'text-brand-cyan' : ''} />
                {!collapsed && <span className="whitespace-nowrap">{label}</span>}
              </>
            )}
          </NavLink>
        ))}
      </nav>

      <button
        onClick={() => setCollapsed((c) => !c)}
        className="m-3 flex items-center justify-center gap-2 rounded-xl border border-white/[0.06] py-2 text-slate-500 hover:text-slate-200 hover:bg-white/[0.04] transition-colors"
      >
        {collapsed ? <ChevronRight size={16} /> : <><ChevronLeft size={16} /><span className="text-xs">Collapse</span></>}
      </button>
    </aside>
  );
}
