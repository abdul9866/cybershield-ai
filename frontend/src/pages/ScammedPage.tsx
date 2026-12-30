import React, { useEffect, useState } from 'react';
import { useLocation } from 'react-router-dom';
import {
  AlertCircle,
  CheckCircle2,
  Download,
  ExternalLink,
  FileWarning,
  PhoneCall,
  Trash2,
} from 'lucide-react';
import api, { getApiErrorMessage } from '../services/api';
import type { IncidentReport } from '../types';
import { useApp } from '../context/AppContext';
import { EmergencyCallBar } from '../components/EmergencyCallBar';
import { SpeakProblemCard } from '../components/SpeakProblemCard';

export const ScammedPage: React.FC = () => {
  const { language, t } = useApp();
  const location = useLocation();
  const prefill = (location.state as any) || {};

  const [category, setCategory] = useState(prefill.category || 'fake_kyc');
  const [incidentDate, setIncidentDate] = useState(new Date().toISOString().slice(0, 10));
  const [channel, setChannel] = useState(prefill.channel || 'SMS');
  const [suspectedContact, setSuspectedContact] = useState(prefill.suspectedContact || '');
  const [lossAmount, setLossAmount] = useState('');
  const [description, setDescription] = useState(prefill.prefillDescription || '');
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState<string | null>(null);
  const [reports, setReports] = useState<IncidentReport[]>([]);

  const loadReports = async () => {
    try {
      const { data } = await api.get<IncidentReport[]>('/reports');
      setReports(data);
    } catch {
      // ignore
    }
  };

  useEffect(() => {
    void loadReports();
  }, []);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setSuccess(null);
    setSubmitting(true);
    try {
      const { data } = await api.post<IncidentReport>('/reports', {
        scan_id: prefill.scanId || undefined,
        category,
        incident_date: incidentDate,
        channel,
        suspected_contact: suspectedContact.trim() || undefined,
        financial_loss_amount: lossAmount ? Number(lossAmount) : undefined,
        description: description.trim(),
        status: 'ready_to_file',
      });
      setSuccess(`Incident draft saved (${data.reference_code}). Remember to call 1930 or file at cybercrime.gov.in.`);
      setDescription('');
      setLossAmount('');
      await loadReports();
    } catch (err) {
      setError(getApiErrorMessage(err));
    } finally {
      setSubmitting(false);
    }
  };

  const handleDownload = async (id: number, refCode: string, lang: 'en' | 'te') => {
    try {
      const resp = await api.get(`/reports/${id}/download?lang=${lang}`, { responseType: 'blob' });
      const url = window.URL.createObjectURL(new Blob([resp.data], { type: 'text/plain;charset=utf-8' }));
      const a = document.createElement('a');
      a.href = url;
      a.download = `${refCode}_${lang}.txt`;
      a.click();
      window.URL.revokeObjectURL(url);
    } catch (err) {
      setError(getApiErrorMessage(err));
    }
  };

  const handleDelete = async (id: number) => {
    await api.delete(`/reports/${id}`);
    await loadReports();
  };

  return (
    <div className="space-y-6">
      <div className="space-y-1">
        <div className="flex items-center gap-2.5">
          <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-red-600/15 text-red-600 dark:text-red-400">
            <FileWarning className="h-5 w-5" />
          </div>
          <h1 className="text-2xl font-extrabold text-slate-900 dark:text-white">{t.scammed.title}</h1>
        </div>
        <p className="text-sm text-slate-600 dark:text-slate-400">{t.scammed.subtitle}</p>
      </div>

      {/* Emergency Direct Call Buttons */}
      <EmergencyCallBar showFamily />

      {/* Interactive Telugu/English Voice Input — fills report description directly */}
      <SpeakProblemCard embeddedInForm onTranscript={(spoken) => setDescription(spoken)} />

      {/* Emergency Helpline Card */}
      <div className="cs-card border-2 border-red-500/40 bg-red-500/5 p-5 space-y-3">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <h2 className="flex items-center gap-2 text-base font-extrabold text-red-700 dark:text-red-300">
            <PhoneCall className="h-5 w-5" />
            {t.scammed.emergencyTitle}
          </h2>
          <div className="flex flex-wrap gap-2">
            <a href="tel:1930" className="cs-btn-danger py-2 text-xs">
              <PhoneCall className="h-3.5 w-3.5" /> Call 1930
            </a>
            <a
              href="https://cybercrime.gov.in/"
              target="_blank"
              rel="noopener noreferrer"
              className="cs-btn-secondary py-2 text-xs"
            >
              cybercrime.gov.in <ExternalLink className="h-3.5 w-3.5" />
            </a>
          </div>
        </div>
        <ol className="list-inside list-decimal space-y-1.5 text-xs leading-relaxed text-slate-700 dark:text-slate-200">
          <li>{t.scammed.step1}</li>
          <li>{t.scammed.step2}</li>
          <li>{t.scammed.step3}</li>
          <li>{t.scammed.step4}</li>
        </ol>
      </div>

      {/* Incident Form */}
      <form onSubmit={handleSubmit} className="cs-card space-y-4 p-5 md:p-6">
        <div className="grid grid-cols-1 gap-4 md:grid-cols-3">
          <div>
            <label className="mb-1 block text-xs font-semibold text-slate-700 dark:text-slate-300">
              {t.scammed.categoryLabel}
            </label>
            <select value={category} onChange={(e) => setCategory(e.target.value)} className="cs-input">
              <option value="digital_arrest">Digital Arrest Scam</option>
              <option value="fake_kyc">Fake KYC Update</option>
              <option value="fake_job">Fake Job / Task Scam</option>
              <option value="otp_scam">OTP Scam</option>
              <option value="bank_impersonation">Bank Impersonation</option>
              <option value="lottery_scam">Lottery / Prize Scam</option>
              <option value="payment_scam">UPI / Payment Scam</option>
              <option value="phishing_url">Phishing Website</option>
            </select>
          </div>
          <div>
            <label className="mb-1 block text-xs font-semibold text-slate-700 dark:text-slate-300">
              {t.scammed.dateLabel}
            </label>
            <input type="date" value={incidentDate} onChange={(e) => setIncidentDate(e.target.value)} className="cs-input" />
          </div>
          <div>
            <label className="mb-1 block text-xs font-semibold text-slate-700 dark:text-slate-300">
              {t.scammed.channelLabel}
            </label>
            <select value={channel} onChange={(e) => setChannel(e.target.value)} className="cs-input">
              <option value="SMS">SMS</option>
              <option value="Phone Call">Phone / Video Call</option>
              <option value="WhatsApp">WhatsApp</option>
              <option value="Telegram">Telegram</option>
              <option value="Website/URL">Website / URL</option>
              <option value="UPI/QR">UPI / QR Code</option>
              <option value="Email">Email</option>
            </select>
          </div>
        </div>

        <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
          <div>
            <label className="mb-1 block text-xs font-semibold text-slate-700 dark:text-slate-300">
              {t.scammed.contactLabel}
            </label>
            <input
              type="text"
              value={suspectedContact}
              onChange={(e) => setSuspectedContact(e.target.value)}
              className="cs-input"
              placeholder="e.g., +91 98XXXXXXXX, scammer@upi, or fake URL"
            />
          </div>
          <div>
            <label className="mb-1 block text-xs font-semibold text-slate-700 dark:text-slate-300">
              {t.scammed.lossLabel}
            </label>
            <input
              type="number"
              min="0"
              step="0.01"
              value={lossAmount}
              onChange={(e) => setLossAmount(e.target.value)}
              className="cs-input"
              placeholder="0.00"
            />
          </div>
        </div>

        <div>
          <label className="mb-1 block text-xs font-semibold text-slate-700 dark:text-slate-300">
            {t.scammed.descLabel}
          </label>
          <textarea
            rows={4}
            required
            minLength={10}
            value={description}
            onChange={(e) => setDescription(e.target.value)}
            className="cs-input"
            placeholder={t.scammed.descPlaceholder}
          />
        </div>

        {error && (
          <p className="flex items-center gap-2 rounded-xl bg-red-500/10 p-3 text-xs font-medium text-red-600 dark:text-red-400">
            <AlertCircle className="h-4 w-4 shrink-0" /> {error}
          </p>
        )}
        {success && (
          <p className="flex items-center gap-2 rounded-xl bg-emerald-500/10 p-3 text-xs font-medium text-emerald-700 dark:text-emerald-300">
            <CheckCircle2 className="h-4 w-4 shrink-0" /> {success}
          </p>
        )}

        <button type="submit" disabled={submitting} className="cs-btn-primary">
          <FileWarning className="h-4 w-4" />
          {submitting ? t.common.loading : t.scammed.submitDraft}
        </button>

        <p className="text-xs text-slate-500 dark:text-slate-400">{t.scammed.disclaimer}</p>
      </form>

      {/* Saved Reports List */}
      <div className="space-y-3">
        <h2 className="text-base font-bold text-slate-900 dark:text-white">{t.scammed.savedReports}</h2>
        {reports.length === 0 ? (
          <div className="cs-card p-6 text-center text-sm text-slate-500">{t.common.noData}</div>
        ) : (
          reports.map((r) => (
            <div key={r.id} className="cs-card p-5 space-y-3">
              <div className="flex flex-wrap items-start justify-between gap-3">
                <div>
                  <span className="font-mono text-xs font-bold text-blue-600 dark:text-cyan-400">{r.reference_code}</span>
                  <h3 className="text-sm font-bold text-slate-900 dark:text-white">
                    {r.category.replace('_', ' ').toUpperCase()} — {r.channel}
                  </h3>
                  <p className="text-xs text-slate-500">
                    {new Date(r.created_at).toLocaleString()} • Status: {r.status}
                    {r.financial_loss_amount ? ` • Loss: ${r.currency} ${r.financial_loss_amount.toLocaleString()}` : ''}
                  </p>
                </div>
                <div className="flex flex-wrap gap-2">
                  <button type="button" onClick={() => handleDownload(r.id, r.reference_code, 'en')} className="cs-btn-secondary py-1.5 text-xs">
                    <Download className="h-3.5 w-3.5" /> {t.scammed.downloadEn}
                  </button>
                  <button type="button" onClick={() => handleDownload(r.id, r.reference_code, 'te')} className="cs-btn-secondary py-1.5 text-xs">
                    <Download className="h-3.5 w-3.5" /> {t.scammed.downloadTe}
                  </button>
                  <button type="button" onClick={() => handleDelete(r.id)} className="inline-flex items-center rounded-xl border border-red-500/30 p-2 text-red-500 hover:bg-red-500/10" aria-label="Delete report">
                    <Trash2 className="h-3.5 w-3.5" />
                  </button>
                </div>
              </div>
              <pre className="max-h-48 overflow-y-auto whitespace-pre-wrap rounded-xl bg-slate-50 p-3 font-sans text-xs text-slate-700 dark:bg-navy-950/70 dark:text-slate-300">
                {language === 'te' ? r.summary_te : r.summary_en}
              </pre>
            </div>
          ))
        )}
      </div>
    </div>
  );
};
