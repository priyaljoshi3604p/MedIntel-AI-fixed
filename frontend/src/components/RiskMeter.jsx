import { motion } from 'framer-motion';
import { levelMeta } from '../lib/status';

const SIZE = 132;
const STROKE = 11;
const RADIUS = (SIZE - STROKE) / 2;
const CIRC = 2 * Math.PI * RADIUS;

export default function RiskMeter({ triageLevel, riskScore }) {
  const meta = levelMeta(triageLevel);
  const score = Math.max(0, Math.min(100, riskScore ?? 0));
  const offset = CIRC - (score / 100) * CIRC;

  return (
    <div className="flex items-center gap-6 flex-wrap">
      <div className="relative shrink-0" style={{ width: SIZE, height: SIZE }}>
        <svg width={SIZE} height={SIZE} className="-rotate-90">
          <circle cx={SIZE / 2} cy={SIZE / 2} r={RADIUS} stroke="rgba(255,255,255,0.07)" strokeWidth={STROKE} fill="none" />
          <motion.circle
            cx={SIZE / 2}
            cy={SIZE / 2}
            r={RADIUS}
            stroke={meta.hex}
            strokeWidth={STROKE}
            strokeLinecap="round"
            fill="none"
            strokeDasharray={CIRC}
            initial={{ strokeDashoffset: CIRC }}
            animate={{ strokeDashoffset: offset }}
            transition={{ duration: 0.9, ease: 'easeOut' }}
            style={{ filter: `drop-shadow(0 0 8px ${meta.hex}66)` }}
          />
        </svg>
        <div className="absolute inset-0 grid place-items-center">
          <div className="text-center">
            <p className="text-2xl font-extrabold text-white leading-none">{score}</p>
            <p className="text-[10px] text-slate-500 uppercase tracking-wide mt-1">/ 100</p>
          </div>
        </div>
      </div>

      <div className="flex flex-col gap-2 min-w-[140px]">
        <span className={meta.badge + ' w-fit'}>{meta.label} priority</span>
        <p className="text-sm text-slate-400">
          {score >= 75 ? 'Immediate attention recommended.' :
           score >= 45 ? 'Timely clinical review advised.' :
           score >= 20 ? 'Routine monitoring suggested.' :
           'No urgent action indicated.'}
        </p>
      </div>
    </div>
  );
}
