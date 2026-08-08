import { motion } from 'framer-motion';
import { CheckCircle2, CircleAlert, CircleDashed, Loader2 } from 'lucide-react';

function iconFor(status) {
  const s = (status || '').toLowerCase();
  if (s.includes('fail') || s.includes('error')) return { Icon: CircleAlert, cls: 'text-status-emergency' };
  if (s.includes('skip')) return { Icon: CircleDashed, cls: 'text-slate-500' };
  if (s.includes('progress') || s.includes('running')) return { Icon: Loader2, cls: 'text-brand-cyan animate-spin' };
  return { Icon: CheckCircle2, cls: 'text-status-low' };
}

export default function AgentStatus({ trace }) {
  if (!trace || trace.length === 0) return null;
  return (
    <div>
      <h3 className="text-sm font-semibold text-slate-200 mb-4">Agent pipeline</h3>
      <ol className="relative border-l border-white/10 ml-2 space-y-5">
        {trace.map((step, i) => {
          const { Icon, cls } = iconFor(step.status);
          return (
            <motion.li
              key={i}
              initial={{ opacity: 0, x: -6 }}
              animate={{ opacity: 1, x: 0 }}
              transition={{ delay: i * 0.05 }}
              className="ml-4"
            >
              <span className="absolute -left-[9px] mt-0.5 grid place-items-center h-4 w-4 rounded-full bg-base-950">
                <Icon size={16} className={cls} />
              </span>
              <p className="text-sm font-medium text-slate-100">{step.agent}</p>
              <p className="text-xs text-slate-500 mt-0.5">
                {step.status}{step.summary ? ` · ${step.summary}` : ''}
              </p>
            </motion.li>
          );
        })}
      </ol>
    </div>
  );
}
