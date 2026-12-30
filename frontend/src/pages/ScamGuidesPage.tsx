import React, { useEffect, useState } from 'react';
import { BookOpen, ChevronDown, ChevronUp, ShieldAlert, ShieldCheck, XCircle } from 'lucide-react';
import api from '../services/api';
import type { ScamGuide } from '../types';
import { useApp } from '../context/AppContext';
import { RiskBadge } from '../components/RiskBadge';
import { ScamIllustrations } from '../components/ScamIllustrations';

export const ScamGuidesPage: React.FC = () => {
  const { language, t } = useApp();
  const [guides, setGuides] = useState<ScamGuide[]>([]);
  const [expanded, setExpanded] = useState<string | null>('digital_arrest');

  useEffect(() => {
    api.get<{ guides: ScamGuide[] }>('/scam-guides').then((res) => setGuides(res.data.guides));
  }, []);

  return (
    <div className="space-y-6">
      <div className="space-y-1">
        <div className="flex items-center gap-2.5">
          <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-blue-600/15 text-blue-600 dark:text-blue-400">
            <BookOpen className="h-5 w-5" />
          </div>
          <h1 className="text-2xl font-extrabold text-slate-900 dark:text-white">{t.nav.guides}</h1>
        </div>
        <p className="text-sm text-slate-600 dark:text-slate-400">
          {language === 'te'
            ? 'సాధారణ సైబర్ మోసాలను గుర్తించడం, హెచ్చరిక సంకేతాలు మరియు తక్షణ భద్రతా చర్యల గురించి తెలుసుకోండి.'
            : 'Learn how common Indian cyber frauds work, warning signs to watch for, and what you should never share.'}
        </p>
      </div>

      <div className="space-y-3">
        {guides.map((g) => {
          const isOpen = expanded === g.id;
          const title = language === 'te' ? g.title_te : g.title_en;
          const what = language === 'te' ? g.what_te : g.what_en;
          const signs = language === 'te' ? g.warning_signs_te : g.warning_signs_en;
          const example = language === 'te' ? g.example_te : g.example_en;
          const identify = language === 'te' ? g.identify_te : g.identify_en;
          const action = language === 'te' ? g.action_te : g.action_en;
          const never = language === 'te' ? g.never_share_te : g.never_share_en;

          return (
            <div key={g.id} className="cs-card overflow-hidden">
              <button
                type="button"
                onClick={() => setExpanded(isOpen ? null : g.id)}
                className="flex w-full items-center justify-between gap-4 p-5 text-left transition hover:bg-slate-50 dark:hover:bg-navy-850/60"
              >
                <div className="flex flex-wrap items-center gap-3">
                  <RiskBadge level={g.severity} />
                  <h2 className="text-base font-bold text-slate-900 dark:text-white">{title}</h2>
                </div>
                {isOpen ? <ChevronUp className="h-5 w-5 text-slate-400" /> : <ChevronDown className="h-5 w-5 text-slate-400" />}
              </button>

              {isOpen && (
                <div className="space-y-4 border-t border-slate-200 px-5 pb-5 pt-4 text-sm dark:border-slate-800">
                  {/* Friendly 3-step picture-based story */}
                  <ScamIllustrations categoryId={g.id} />
                  <p className="leading-relaxed text-slate-700 dark:text-slate-300">{what}</p>

                  <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
                    <div className="rounded-xl border border-amber-500/25 bg-amber-500/5 p-4">
                      <h3 className="mb-2 flex items-center gap-1.5 text-xs font-bold uppercase tracking-wide text-amber-700 dark:text-amber-300">
                        <ShieldAlert className="h-4 w-4" />
                        {language === 'te' ? 'హెచ్చరిక సంకేతాలు' : 'Common Warning Signs'}
                      </h3>
                      <ul className="list-inside list-disc space-y-1 text-xs text-slate-700 dark:text-slate-300">
                        {signs.map((s, i) => (
                          <li key={i}>{s}</li>
                        ))}
                      </ul>
                    </div>

                    <div className="rounded-xl border border-red-500/25 bg-red-500/5 p-4">
                      <h3 className="mb-2 flex items-center gap-1.5 text-xs font-bold uppercase tracking-wide text-red-700 dark:text-red-300">
                        <XCircle className="h-4 w-4" />
                        {language === 'te' ? 'ఎప్పుడూ పంచుకోవద్దు' : 'Never Share'}
                      </h3>
                      <p className="text-xs leading-relaxed text-slate-700 dark:text-slate-300">{never}</p>
                    </div>
                  </div>

                  <div className="rounded-xl bg-slate-100 p-4 dark:bg-navy-950/70">
                    <p className="mb-1 text-xs font-semibold uppercase text-slate-500 dark:text-slate-400">
                      {language === 'te' ? 'ఉదాహరణ' : 'Example Scenario'}
                    </p>
                    <p className="italic text-xs text-slate-700 dark:text-slate-300">{example}</p>
                  </div>

                  <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
                    <div className="rounded-xl border border-blue-500/25 bg-blue-500/5 p-4">
                      <p className="mb-1 text-xs font-bold text-blue-700 dark:text-blue-300">
                        {language === 'te' ? 'ఎలా గుర్తించాలి' : 'How to Identify It'}
                      </p>
                      <p className="text-xs leading-relaxed text-slate-700 dark:text-slate-300">{identify}</p>
                    </div>
                    <div className="rounded-xl border border-emerald-500/25 bg-emerald-500/5 p-4">
                      <p className="mb-1 flex items-center gap-1.5 text-xs font-bold text-emerald-700 dark:text-emerald-300">
                        <ShieldCheck className="h-4 w-4" />
                        {language === 'te' ? 'మీరు ఏమి చేయాలి' : 'What You Should Do'}
                      </p>
                      <p className="text-xs leading-relaxed text-slate-700 dark:text-slate-300">{action}</p>
                    </div>
                  </div>
                </div>
              )}
            </div>
          );
        })}
      </div>
    </div>
  );
};
