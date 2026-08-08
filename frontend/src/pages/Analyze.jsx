import { useState } from 'react';
import { motion } from 'framer-motion';
import { User, Activity, MessageSquareText, Paperclip, Sparkles, Loader2, ListChecks, BookOpen, Lightbulb } from 'lucide-react';
import UploadCard from '../components/UploadCard';
import VitalForm from '../components/VitalForm';
import RiskMeter from '../components/RiskMeter';
import RecommendationCard from '../components/RecommendationCard';
import AgentStatus from '../components/AgentStatus';
import { analyzeCase } from '../services/api';

const EMPTY_VITALS = {
  temperature: null, heart_rate: null, systolic: null, diastolic: null, oxygen_saturation: null,
};

function Section({ icon: Icon, title, children }) {
  return (
    <div className="card">
      <h2 className="flex items-center gap-2 text-sm font-semibold text-slate-200 mb-4">
        <Icon size={16} className="text-brand-cyan" /> {title}
      </h2>
      {children}
    </div>
  );
}

export default function Analyze() {
  const [patient, setPatient] = useState({ name: '', age: '', sex: '', history: '' });
  const [vitals, setVitals] = useState(EMPTY_VITALS);
  const [symptoms, setSymptoms] = useState('');
  const [uploads, setUploads] = useState([]);
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const submit = async (e) => {
    e.preventDefault();
    setError('');
    setLoading(true);
    setResult(null);
    try {
      const res = await analyzeCase({
        patient: { ...patient, age: patient.age ? Number(patient.age) : null },
        vitals,
        symptoms,
        uploadIds: uploads.map((u) => u.upload_id),
      });
      setResult(res);
    } catch (e2) {
      setError(e2.message || 'Analysis failed');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-extrabold text-white tracking-tight">Analyze a case</h1>
        <p className="text-slate-400 mt-1">Enter what you have — patient info, vitals, symptoms, or files — and run the multi-agent analysis pipeline.</p>
      </div>

      <form onSubmit={submit} className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="lg:col-span-2 space-y-6">
          <Section icon={User} title="Patient">
            <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
              <div>
                <label htmlFor="p-name" className="label-sm mb-1.5 block">Name</label>
                <input id="p-name" className="input-field" value={patient.name} onChange={(e) => setPatient({ ...patient, name: e.target.value })} placeholder="Jane Doe" />
              </div>
              <div>
                <label htmlFor="p-age" className="label-sm mb-1.5 block">Age</label>
                <input id="p-age" type="number" className="input-field" value={patient.age} onChange={(e) => setPatient({ ...patient, age: e.target.value })} placeholder="42" />
              </div>
              <div>
                <label htmlFor="p-sex" className="label-sm mb-1.5 block">Sex</label>
                <input id="p-sex" className="input-field" value={patient.sex} onChange={(e) => setPatient({ ...patient, sex: e.target.value })} placeholder="F / M / other" />
              </div>
            </div>
            <label htmlFor="p-history" className="label-sm mb-1.5 mt-4 block">Relevant history</label>
            <textarea id="p-history" rows={2} className="input-field resize-none" value={patient.history} onChange={(e) => setPatient({ ...patient, history: e.target.value })} placeholder="e.g. type 2 diabetes, prior MI..." />
          </Section>

          <Section icon={Activity} title="Vitals">
            <VitalForm vitals={vitals} onChange={setVitals} />
          </Section>

          <Section icon={MessageSquareText} title="Symptoms">
            <textarea rows={4} className="input-field resize-none" value={symptoms} onChange={(e) => setSymptoms(e.target.value)} placeholder="e.g. fever since yesterday, mild headache, no chest pain..." />
          </Section>

          <Section icon={Paperclip} title="Attachments">
            <UploadCard uploads={uploads} onUploadsChange={setUploads} />
          </Section>

          {error && (
            <div className="rounded-xl border border-status-emergency/25 bg-status-emergency/10 px-4 py-3 text-sm text-status-emergency">
              {error}
            </div>
          )}

          <button type="submit" disabled={loading} className="btn-primary w-full sm:w-auto">
            {loading ? <><Loader2 size={16} className="animate-spin" /> Analyzing…</> : <><Sparkles size={16} /> Run analysis</>}
          </button>
        </div>

        {/* Sticky result rail on large screens */}
        <div className="space-y-6 lg:sticky lg:top-24 self-start">
          {!result && !loading && (
            <div className="card flex flex-col items-center justify-center text-center py-14 gap-2">
              <Sparkles size={22} className="text-slate-600" />
              <p className="text-sm text-slate-500">Results will appear here once you run an analysis.</p>
            </div>
          )}

          {loading && (
            <div className="card flex flex-col items-center justify-center text-center py-14 gap-3">
              <Loader2 size={22} className="animate-spin text-brand-cyan" />
              <p className="text-sm text-slate-400">Running intake → vitals → symptoms → vision → knowledge → decision…</p>
            </div>
          )}

          {result && (
            <motion.div initial={{ opacity: 0, y: 8 }} animate={{ opacity: 1, y: 0 }} className="space-y-6">
              <div className="card">
                <RiskMeter triageLevel={result.triage_level} riskScore={result.risk_score} />
              </div>

              <div className="card">
                <h3 className="flex items-center gap-2 text-sm font-semibold text-slate-200 mb-3">
                  <ListChecks size={16} className="text-brand-cyan" /> Findings
                </h3>
                <ul className="space-y-2">
                  {result.findings.map((f, i) => (
                    <li key={i} className="flex gap-2.5 text-sm text-slate-300">
                      <span className="mt-1.5 h-1.5 w-1.5 rounded-full bg-brand-violet shrink-0" />{f}
                    </li>
                  ))}
                </ul>
              </div>

              <div className="card">
                <h3 className="flex items-center gap-2 text-sm font-semibold text-slate-200 mb-2">
                  <Lightbulb size={16} className="text-brand-cyan" /> Explanation
                </h3>
                <p className="text-sm text-slate-400 leading-relaxed">{result.explanation}</p>
              </div>

              {result.knowledge_snippets?.length > 0 && (
                <div className="card">
                  <h3 className="flex items-center gap-2 text-sm font-semibold text-slate-200 mb-3">
                    <BookOpen size={16} className="text-brand-cyan" /> Referenced guidelines
                  </h3>
                  <ul className="space-y-2">
                    {result.knowledge_snippets.map((s, i) => (
                      <li key={i} className="text-sm text-slate-400 border-l-2 border-white/10 pl-3">{s}</li>
                    ))}
                  </ul>
                </div>
              )}

              <RecommendationCard recommendations={result.recommendations} disclaimer={result.disclaimer} />

              <div className="card">
                <AgentStatus trace={result.agent_trace} />
              </div>
            </motion.div>
          )}
        </div>
      </form>
    </div>
  );
}
