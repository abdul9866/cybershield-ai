import React, { useState } from 'react';
import { AlertCircle, MessageSquareWarning, Search } from 'lucide-react';
import api, { getApiErrorMessage } from '../services/api';
import type { ScanResult } from '../types';
import { useApp } from '../context/AppContext';
import { ScanResultCard } from '../components/ScanResultCard';

const SMS_SAMPLES = [
  {
    label: 'Digital Arrest',
    text: 'URGENT: CBI Mumbai Police has registered a money laundering case against your Aadhaar. Stay on Skype video call for digital arrest verification and transfer funds to RBI safe account.',
  },
  {
    label: 'Fake KYC',
    text: 'Dear customer, your SBI account will be blocked today due to expired KYC. Update your PAN card immediately at http://sbi-kyc-update.xyz/login',
  },
  {
    label: 'Fake Job',
    text: 'Congratulations! Work from home part-time job: Earn Rs 5000 daily by rating hotels on Google Maps. Pay Rs 1500 registration fee via Telegram now!',
  },
  {
    label: 'Legitimate Bank Alert',
    text: 'Rs. 450.00 debited from your HDFC Bank A/c XX4821 on 12-03-26 to SWIGGY via UPI. If not done by you, call HDFC official helpline 18002586161.',
  },
];

export const SMSScannerPage: React.FC = () => {
  const { language, t } = useApp();
  const [message, setMessage] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [result, setResult] = useState<ScanResult | null>(null);

  const handleAnalyze = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!message.trim()) return;
    setError(null);
    setLoading(true);
    try {
      const { data } = await api.post<ScanResult>('/scan/sms', {
        message: message.trim(),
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
          <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-blue-600/15 text-blue-600 dark:text-blue-400">
            <MessageSquareWarning className="h-5 w-5" />
          </div>
          <h1 className="text-2xl font-extrabold text-slate-900 dark:text-white">{t.scanner.smsTitle}</h1>
        </div>
        <p className="text-sm text-slate-600 dark:text-slate-400">{t.scanner.smsSubtitle}</p>
      </div>

      <form onSubmit={handleAnalyze} className="cs-card space-y-4 p-5 md:p-6">
        <textarea
          rows={5}
          required
          minLength={3}
          maxLength={4000}
          value={message}
          onChange={(e) => setMessage(e.target.value)}
          className="cs-input resize-y font-sans"
          placeholder={t.scanner.smsPlaceholder}
        />

        <div className="space-y-2">
          <p className="text-xs font-medium text-slate-500 dark:text-slate-400">{t.scanner.smsSamples}</p>
          <div className="flex flex-wrap gap-2">
            {SMS_SAMPLES.map((s) => (
              <button
                key={s.label}
                type="button"
                onClick={() => setMessage(s.text)}
                className="rounded-lg border border-slate-200 bg-slate-50 px-2.5 py-1 text-xs font-medium text-slate-700 transition hover:border-blue-400 hover:text-blue-600 dark:border-slate-700 dark:bg-navy-850 dark:text-slate-300 dark:hover:border-blue-500"
              >
                {s.label}
              </button>
            ))}
          </div>
        </div>

        {error && (
          <div className="flex items-center gap-2 rounded-xl bg-red-500/10 p-3 text-xs font-medium text-red-600 dark:text-red-400">
            <AlertCircle className="h-4 w-4 shrink-0" />
            {error}
          </div>
        )}

        <button type="submit" disabled={loading || message.trim().length < 3} className="cs-btn-primary">
          <Search className="h-4 w-4" />
          {loading ? t.scanner.analyzing : t.scanner.analyzeBtn}
        </button>
      </form>

      {result && <ScanResultCard result={result} />}
    </div>
  );
};
