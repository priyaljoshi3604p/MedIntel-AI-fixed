import { UserRound } from 'lucide-react';

export default function PatientCard({ patient }) {
  if (!patient) return null;
  return (
    <div className="card flex items-start gap-3">
      <div className="h-10 w-10 rounded-full grid place-items-center bg-gradient-to-br from-brand-cyan/20 to-brand-violet/20 shrink-0">
        <UserRound size={18} className="text-brand-cyan" />
      </div>
      <div className="min-w-0">
        <p className="font-semibold text-slate-100">{patient.name || 'Unnamed patient'}</p>
        <p className="text-xs text-slate-500 mt-0.5">
          {patient.age ? `Age ${patient.age}` : 'Age unknown'}
          {patient.sex ? ` · ${patient.sex}` : ''}
        </p>
        {patient.history && <p className="text-sm text-slate-400 mt-2">{patient.history}</p>}
      </div>
    </div>
  );
}
