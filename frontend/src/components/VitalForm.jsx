import { Thermometer, HeartPulse, Gauge, Droplets } from 'lucide-react';

const FIELDS = [
  { key: 'temperature', label: 'Temperature', unit: '°C', step: '0.1', icon: Thermometer },
  { key: 'heart_rate', label: 'Heart rate', unit: 'bpm', step: '1', icon: HeartPulse },
  { key: 'systolic', label: 'Systolic BP', unit: 'mmHg', step: '1', icon: Gauge },
  { key: 'diastolic', label: 'Diastolic BP', unit: 'mmHg', step: '1', icon: Gauge },
  { key: 'oxygen_saturation', label: 'Oxygen sat.', unit: '%', step: '0.1', icon: Droplets },
];

export default function VitalForm({ vitals, onChange }) {
  const update = (key, value) => {
    onChange({ ...vitals, [key]: value === '' ? null : Number(value) });
  };

  return (
    <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
      {FIELDS.map((f) => (
        <div key={f.key}>
          <label htmlFor={f.key} className="label-sm mb-1.5 flex items-center gap-1.5">
            <f.icon size={13} className="text-brand-cyan" />
            {f.label}
          </label>
          <div className="relative">
            <input
              id={f.key}
              type="number"
              step={f.step}
              value={vitals[f.key] ?? ''}
              onChange={(e) => update(f.key, e.target.value)}
              className="input-field pr-14"
              placeholder="—"
            />
            <span className="absolute right-3.5 top-1/2 -translate-y-1/2 text-xs text-slate-500">{f.unit}</span>
          </div>
        </div>
      ))}
    </div>
  );
}
