import React from 'react';
import { useApp } from '../context/AppContext';

/**
 * Simple, high-visibility two-option language switch (no dropdowns).
 * Default language is English; clicking immediately switches the entire UI.
 */
export const LanguageSwitch: React.FC<{ compact?: boolean }> = ({ compact = false }) => {
  const { language, setLanguage } = useApp();
  const baseBtn = compact ? 'px-2.5 py-1.5 text-xs' : 'px-4 py-2 text-sm';

  return (
    <div
      role="group"
      aria-label="Language switch"
      className="inline-flex items-center rounded-2xl border border-slate-200 bg-slate-100 p-1 dark:border-slate-700 dark:bg-navy-850"
    >
      <button
        type="button"
        onClick={() => void setLanguage('en')}
        aria-pressed={language === 'en'}
        className={`inline-flex items-center gap-1.5 rounded-xl font-bold transition ${baseBtn} ${
          language === 'en'
            ? 'bg-blue-600 text-white shadow-sm'
            : 'text-slate-700 hover:text-slate-950 dark:text-slate-300 dark:hover:text-white'
        }`}
      >
        <span aria-hidden="true">🇺🇸</span>
        <span>English</span>
      </button>
      <button
        type="button"
        onClick={() => void setLanguage('te')}
        aria-pressed={language === 'te'}
        className={`inline-flex items-center gap-1.5 rounded-xl font-bold transition ${baseBtn} ${
          language === 'te'
            ? 'bg-blue-600 text-white shadow-sm'
            : 'text-slate-700 hover:text-slate-950 dark:text-slate-300 dark:hover:text-white'
        }`}
      >
        <span aria-hidden="true">🇮🇳</span>
        <span>తెలుగు</span>
      </button>
    </div>
  );
};
