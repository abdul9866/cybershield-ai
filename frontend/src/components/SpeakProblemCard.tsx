import React, { useEffect, useState } from 'react';
import { Mic, Clock } from 'lucide-react';
import api from '../services/api';
import { useApp } from '../context/AppContext';

/**
 * Clearly-labeled FUTURE-READY 'Speak Your Problem' (Telugu Voice Input) module.
 * Does NOT call any paid external speech recognition service unless configured & approved.
 */
export const SpeakProblemCard: React.FC = () => {
  const { language } = useApp();
  const [statusMsg, setStatusMsg] = useState<string>('');

  useEffect(() => {
    api
      .get('/speech/status')
      .then((res) => {
        setStatusMsg(language === 'te' ? res.data.message_te : res.data.message_en);
      })
      .catch(() => {
        setStatusMsg(
          language === 'te'
            ? 'తెలుగు వాయిస్ ఇన్‌పుట్ భవిష్యత్తు కోసం సిద్ధంగా ఉంది.'
            : 'Telugu voice input is planned for a future release.'
        );
      });
  }, [language]);

  return (
    <div className="cs-card border-2 border-dashed border-slate-300 bg-slate-50/70 p-4 dark:border-slate-700 dark:bg-navy-950/60">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div className="flex items-start gap-3">
          <div className="flex h-11 w-11 shrink-0 items-center justify-center rounded-2xl bg-slate-200 text-slate-600 dark:bg-navy-800 dark:text-slate-300">
            <Mic className="h-5 w-5" />
          </div>
          <div>
            <div className="flex flex-wrap items-center gap-2">
              <h3 className="text-sm font-bold text-slate-900 dark:text-white">
                {language === 'te' ? 'మీ సమస్యను తెలుగులో మాట్లాడండి' : 'Speak Your Problem (Telugu Voice)'}
              </h3>
              <span className="inline-flex items-center gap-1 rounded-full bg-amber-100 px-2.5 py-0.5 text-[11px] font-bold text-amber-800 dark:bg-amber-900/50 dark:text-amber-200">
                <Clock className="h-3 w-3" />
                {language === 'te' ? 'త్వరలో వస్తుంది (Future Module)' : 'Planned / Not Activated'}
              </span>
            </div>
            <p className="mt-1 text-xs text-slate-600 dark:text-slate-400">{statusMsg}</p>
          </div>
        </div>
      </div>
    </div>
  );
};
