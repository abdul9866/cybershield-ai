import React from 'react';
import { useApp } from '../context/AppContext';

/** Crisp inline SVG US Flag (never degrades to 'US' letters on Windows Chromium) */
const UsFlag: React.FC = () => (
  <svg viewBox="0 0 28 20" className="h-4 w-6 shrink-0 rounded-[3px] shadow-sm ring-1 ring-black/10" aria-hidden="true">
    <rect width="28" height="20" fill="#B22234" />
    <rect y="2" width="28" height="2" fill="#FFFFFF" />
    <rect y="6" width="28" height="2" fill="#FFFFFF" />
    <rect y="10" width="28" height="2" fill="#FFFFFF" />
    <rect y="14" width="28" height="2" fill="#FFFFFF" />
    <rect y="18" width="28" height="2" fill="#FFFFFF" />
    <rect width="12" height="10" fill="#3C3B6E" />
    <circle cx="3" cy="2.5" r="0.7" fill="#FFFFFF" />
    <circle cx="6" cy="2.5" r="0.7" fill="#FFFFFF" />
    <circle cx="9" cy="2.5" r="0.7" fill="#FFFFFF" />
    <circle cx="4.5" cy="5" r="0.7" fill="#FFFFFF" />
    <circle cx="7.5" cy="5" r="0.7" fill="#FFFFFF" />
    <circle cx="3" cy="7.5" r="0.7" fill="#FFFFFF" />
    <circle cx="6" cy="7.5" r="0.7" fill="#FFFFFF" />
    <circle cx="9" cy="7.5" r="0.7" fill="#FFFFFF" />
  </svg>
);

/** Crisp inline SVG Indian Tricolor Flag with Ashoka Chakra */
const IndiaFlag: React.FC = () => (
  <svg viewBox="0 0 28 20" className="h-4 w-6 shrink-0 rounded-[3px] shadow-sm ring-1 ring-black/10" aria-hidden="true">
    <rect width="28" height="6.67" fill="#FF9933" />
    <rect y="6.67" width="28" height="6.67" fill="#FFFFFF" />
    <rect y="13.34" width="28" height="6.66" fill="#138808" />
    <circle cx="14" cy="10" r="2.3" fill="none" stroke="#000080" strokeWidth="0.75" />
    <circle cx="14" cy="10" r="0.55" fill="#000080" />
  </svg>
);

/**
 * Simple two-option country-flag toggle (no dropdowns).
 * Default language is English; one click immediately switches the entire app to Telugu or English.
 */
export const LanguageSwitch: React.FC<{ compact?: boolean }> = ({ compact = false }) => {
  const { language, setLanguage } = useApp();
  const baseBtn = compact ? 'px-3 py-1.5 text-xs' : 'px-4 py-2.5 text-sm';

  return (
    <div
      role="group"
      aria-label="Language switch"
      className="inline-flex items-center rounded-2xl border-2 border-blue-200 bg-white p-1 shadow-sm dark:border-slate-700 dark:bg-navy-850"
    >
      <button
        type="button"
        onClick={() => void setLanguage('en')}
        aria-pressed={language === 'en'}
        className={`inline-flex items-center gap-2 rounded-xl font-extrabold transition ${baseBtn} ${
          language === 'en'
            ? 'bg-blue-600 text-white shadow'
            : 'text-slate-700 hover:bg-slate-100 dark:text-slate-200 dark:hover:bg-navy-800'
        }`}
      >
        <UsFlag />
        <span>English</span>
      </button>
      <button
        type="button"
        onClick={() => void setLanguage('te')}
        aria-pressed={language === 'te'}
        className={`inline-flex items-center gap-2 rounded-xl font-extrabold transition ${baseBtn} ${
          language === 'te'
            ? 'bg-blue-600 text-white shadow'
            : 'text-slate-700 hover:bg-slate-100 dark:text-slate-200 dark:hover:bg-navy-800'
        }`}
      >
        <IndiaFlag />
        <span>తెలుగు</span>
      </button>
    </div>
  );
};
