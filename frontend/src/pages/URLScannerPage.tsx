import React, { useState } from 'react';
import { AlertCircle, Link2, Search, ShieldCheck } from 'lucide-react';
import api, { getApiErrorMessage } from '../services/api';
import type { ScanResult } from '../types';
import { useApp } from '../context/AppContext';
import { ScanResultCard } from '../components/ScanResultCard';

const URL_SAMPLES = [
  { label: 'Brand Spoof (.xyz)', url: 'https://sbi-kyc-update.xyz/login/verify' },
  { label: 'Raw IP Phish', url: 'http://192.168.1.55/hdfc/netbanking' },
  { label: 'Shortened Link', url: 'http://bit.ly/free-lottery-prize-claim' },
  { label: 'Official Bank Site', url: 'https://www.sbi.co.in/web/personal-banking' },
];

export const URLScannerPage: React.FC = () => {
  const { language, t } = useApp();
  const [url, setUrl] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [result, setResult] = useState<ScanResult | null>(null);

  const handleAnalyze = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!url.trim()) return;
    setError(null);
    setLoading(true);
    try {
      const { data } = await api.post<ScanResult>('/scan/url', {
        url: url.trim(),
        language,
      });
      setResult(data);
    } catch (err) {
      setError(getApiErrorMessage(err));
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-6">
      <div className="space-y-1">
        <div className="flex items-center gap-2.5">
          <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-cyan-600/15 text-cyan-600 dark:text-cyan-400">
            <Link2 className="h-5 w-5" />
          </div>
          <h1 className="text-2xl font-extrabold text-slate-900 dark:text-white">{t.scanner.urlTitle}</h1>
        </div>
        <p className="text-sm text-slate-600 dark:text-slate-400">{t.scanner.urlSubtitle}</p>
        <div className="inline-flex items-center gap-1.5 rounded-lg border border-emerald-500/30 bg-emerald-500/10 px-2.5 py-1 text-xs font-medium text-emerald-700 dark:text-emerald-300">
          <ShieldCheck className="h-3.5 w-3.5" />
          {t.scanner.urlSafetyBadge}
        </div>
      </div>

      <form onSubmit={handleAnalyze} className="cs-card space-y-4 p-5 md:p-6">
        <input
          type="text"
          required
          value={url}
          onChange={(e) => setUrl(e.target.value)}
          className="cs-input font-mono"
          placeholder={t.scanner.urlPlaceholder}
        />

        <div className="flex flex-wrap gap-2">
          {URL_SAMPLES.map((s) => (
            <button
              key={s.label}
              type="button"
              onClick={() => setUrl(s.url)}
              className="rounded-lg border border-slate-200 bg-slate-50 px-2.5 py-1 text-xs font-medium text-slate-700 transition hover:border-cyan-400 hover:text-cyan-600 dark:border-slate-700 dark:bg-navy-850 dark:text-slate-300"
            >
              {s.label}
            </button>
          ))}
        </div>

        {error && (
          <div className="flex items-center gap-2 rounded-xl bg-red-500/10 p-3 text-xs font-medium text-red-600 dark:text-red-400">
            <AlertCircle className="h-4 w-4 shrink-0" />
            {error}
          </div>
        )}

        <button type="submit" disabled={loading || url.trim().length < 3} className="cs-btn-primary">
          <Search className="h-4 w-4" />
          {loading ? t.scanner.analyzing : t.scanner.analyzeBtn}
        </button>
      </form>

      {result && <ScanResultCard result={result} />}
    </div>
  );
};
