import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import {
  AlertCircle,
  Bell,
  Check,
  Cpu,
  ExternalLink,
  FileWarning,
  Info,
  QrCode,
  ShieldCheck,
} from 'lucide-react';
import type { ScanResult, TrustedContact } from '../types';
import { useApp } from '../context/AppContext';
import { RiskBadge, RiskScoreGauge } from './RiskBadge';
import api, { getApiErrorMessage } from '../services/api';

interface Props {
  result: ScanResult;
}

export const ScanResultCard: React.FC<Props> = ({ result }) => {
  const { language, t, settings } = useApp();
  const navigate = useNavigate();
  const [contacts, setContacts] = useState<TrustedContact[] | null>(null);
  const [alertStatus, setAlertStatus] = useState<string | null>(null);
  const [alertError, setAlertError] = useState<string | null>(null);
  const [sendingAlert, setSendingAlert] = useState(false);

  const explanation = language === 'te' ? result.explanation_te : result.explanation_en;
  const recommendation = language === 'te' ? result.recommendation_te : result.recommendation_en;
  const catLabel = language === 'te' ? result.scam_category_label_te : result.scam_category_label_en;

  const isUpi = result.extracted_details?.qr_payload_type === 'upi';

  const handleOpenFamilyAlert = async () => {
    setAlertError(null);
    setAlertStatus(null);
    try {
      const { data } = await api.get<TrustedContact[]>('/family/contacts');
      if (data.length === 0) {
        setAlertError(
          language === 'te'
            ? 'మొదట సెట్టింగ్‌లలో నమ్మకమైన వ్యక్తిని జోడించి ఫ్యామిలీ అలర్ట్ ఆన్ చేయండి.'
            : 'Please add a trusted contact and enable Family Alert in Settings first.'
        );
        return;
      }
      setContacts(data);
    } catch (err) {
      setAlertError(getApiErrorMessage(err));
    }
  };

  const handleSendAlert = async (contactId: number) => {
    setSendingAlert(true);
    setAlertError(null);
    try {
      const { data } = await api.post('/family/alert', {
        contact_id: contactId,
        scan_id: result.scan_id || undefined,
      });
      setAlertStatus(data.notice || `Alert sent for ${data.contact_name}.`);
      setContacts(null);
    } catch (err) {
      setAlertError(getApiErrorMessage(err));
    } finally {
      setSendingAlert(false);
    }
  };

  const borderAccent =
    result.risk_level === 'HIGH'
      ? 'border-red-500/40'
      : result.risk_level === 'MEDIUM'
      ? 'border-amber-500/40'
      : 'border-emerald-500/40';

  return (
    <div className={`cs-card border-2 ${borderAccent} p-5 md:p-6 space-y-5`}>
      {/* Header row */}
      <div className="flex flex-wrap items-start justify-between gap-4">
        <div className="space-y-1.5">
          <div className="flex flex-wrap items-center gap-2">
            <RiskBadge level={result.risk_level} isUncertain={result.is_uncertain} size="md" />
            <span className="rounded-full bg-slate-100 px-2.5 py-0.5 text-xs font-semibold uppercase tracking-wide text-slate-600 dark:bg-navy-800 dark:text-slate-300">
              {result.scan_type}
            </span>
          </div>
          <h3 className="text-lg font-bold text-slate-900 dark:text-white">{catLabel}</h3>
          <p className="flex items-center gap-1.5 text-xs text-slate-500 dark:text-slate-400">
            <Cpu className="h-3.5 w-3.5" />
            {t.common.modelUsed}: {result.model_name} ({result.inference_ms.toFixed(1)} ms)
          </p>
        </div>

        <div className="min-w-[180px] rounded-xl bg-slate-50 p-3 dark:bg-navy-950/70">
          <p className="text-xs font-medium uppercase tracking-wide text-slate-500 dark:text-slate-400">
            {t.common.riskScore}
          </p>
          <RiskScoreGauge score={result.risk_score} level={result.risk_level} />
          <p className="mt-2 text-xs text-slate-600 dark:text-slate-400">
            {t.common.modelConfidence}:{' '}
            <strong className="text-slate-900 dark:text-slate-200">
              {Math.round(result.model_confidence * 100)}%
            </strong>
          </p>
        </div>
      </div>

      {/* Explicit score vs confidence note */}
      <p className="flex items-center gap-1.5 rounded-lg bg-blue-500/10 px-3 py-2 text-xs text-blue-700 dark:text-blue-300">
        <Info className="h-3.5 w-3.5 shrink-0" />
        {t.scanner.confidenceNote}
      </p>

      {/* UPI QR Extracted Payee Card */}
      {isUpi && (
        <div className="rounded-xl border border-cyan-500/30 bg-cyan-500/5 p-4">
          <h4 className="mb-3 flex items-center gap-2 text-sm font-semibold text-cyan-700 dark:text-cyan-300">
            <QrCode className="h-4 w-4" />
            UPI Payment Details (Read-only — No Payment Initiated)
          </h4>
          <div className="grid grid-cols-1 gap-3 text-sm sm:grid-cols-2">
            <div>
              <span className="text-xs text-slate-500 dark:text-slate-400">{t.scanner.payeeName}</span>
              <p className="font-semibold text-slate-900 dark:text-white">
                {result.extracted_details.payee_name || 'Not specified'}
              </p>
            </div>
            <div>
              <span className="text-xs text-slate-500 dark:text-slate-400">{t.scanner.upiId}</span>
              <p className="font-mono font-semibold text-slate-900 dark:text-white">
                {result.extracted_details.upi_id || 'Missing'}
              </p>
            </div>
            <div>
              <span className="text-xs text-slate-500 dark:text-slate-400">{t.scanner.amount}</span>
              <p className="font-semibold text-slate-900 dark:text-white">
                {result.extracted_details.amount
                  ? `${result.extracted_details.currency || 'INR'} ${Number(result.extracted_details.amount).toLocaleString()}`
                  : t.scanner.openMode}
              </p>
            </div>
            {result.extracted_details.note && (
              <div>
                <span className="text-xs text-slate-500 dark:text-slate-400">Note</span>
                <p className="font-medium text-slate-800 dark:text-slate-200">{result.extracted_details.note}</p>
              </div>
            )}
            <div className="sm:col-span-2">
              <span className="text-xs text-slate-500 dark:text-slate-400">{t.scanner.paymentUri}</span>
              <p className="mt-0.5 break-all rounded-lg bg-slate-100 p-2 font-mono text-xs text-slate-700 dark:bg-navy-950 dark:text-slate-300">
                {result.extracted_details.qr_raw_payload}
              </p>
            </div>
          </div>
        </div>
      )}

      {/* OCR Extracted Text */}
      {result.scan_type === 'image' && result.extracted_text && (
        <div className="rounded-xl border border-slate-200 bg-slate-50 p-4 dark:border-slate-800 dark:bg-navy-950/60">
          <p className="mb-1.5 text-xs font-semibold uppercase tracking-wide text-slate-500 dark:text-slate-400">
            {t.scanner.extractedText}{' '}
            {result.extracted_details?.ocr_confidence
              ? `(OCR confidence: ${Math.round(result.extracted_details.ocr_confidence * 100)}%)`
              : ''}
          </p>
          <p className="whitespace-pre-wrap text-sm text-slate-800 dark:text-slate-200">
            {result.extracted_text}
          </p>
        </div>
      )}

      {/* Explanation */}
      <div className="space-y-2">
        <h4 className="text-sm font-bold text-slate-900 dark:text-white">{t.common.reasons}</h4>
        <p className="text-sm leading-relaxed text-slate-700 dark:text-slate-300">{explanation}</p>
      </div>

      {/* Suspicious keywords */}
      {result.suspicious_keywords && result.suspicious_keywords.length > 0 && (
        <div className="space-y-2">
          <p className="text-xs font-semibold uppercase tracking-wide text-slate-500 dark:text-slate-400">
            {t.common.suspiciousKeywords}
          </p>
          <div className="flex flex-wrap gap-2">
            {result.suspicious_keywords.map((kw, idx) => (
              <span
                key={`${kw}-${idx}`}
                className="rounded-lg border border-red-500/25 bg-red-500/10 px-2.5 py-1 font-mono text-xs font-medium text-red-700 dark:text-red-300"
              >
                {kw}
              </span>
            ))}
          </div>
        </div>
      )}

      {/* Explainable Indicators List */}
      {result.indicators && result.indicators.length > 0 && (
        <div className="space-y-2">
          {result.indicators.map((ind, idx) => (
            <div
              key={`${ind.name}-${idx}`}
              className="flex items-start justify-between gap-3 rounded-xl border border-slate-200 bg-slate-50/70 px-3.5 py-2.5 text-sm dark:border-slate-800 dark:bg-navy-950/60"
            >
              <div className="space-y-0.5">
                <span className="font-medium text-slate-800 dark:text-slate-200">
                  {language === 'te' ? ind.description_te : ind.description_en}
                </span>
              </div>
              {ind.weight > 0 && (
                <span className="shrink-0 rounded-md bg-slate-200 px-2 py-0.5 font-mono text-xs font-semibold text-slate-700 dark:bg-navy-800 dark:text-slate-300">
                  +{ind.weight}
                </span>
              )}
            </div>
          ))}
        </div>
      )}

      {/* Recommendation box */}
      <div className="rounded-xl border border-blue-500/25 bg-blue-500/5 p-4">
        <h4 className="mb-1.5 flex items-center gap-2 text-sm font-bold text-blue-700 dark:text-blue-300">
          <ShieldCheck className="h-4 w-4" />
          {t.common.recommendedAction}
        </h4>
        <p className="text-sm leading-relaxed text-slate-700 dark:text-slate-300">{recommendation}</p>
      </div>

      {/* Action Buttons */}
      <div className="flex flex-wrap items-center gap-3 pt-1">
        {result.risk_level !== 'LOW' && (
          <button
            type="button"
            onClick={() =>
              navigate('/scammed', {
                state: {
                  scanId: result.scan_id,
                  category: result.scam_category,
                  channel: result.scan_type.toUpperCase(),
                  suspectedContact: result.input_summary,
                },
              })
            }
            className="cs-btn-danger"
          >
            <FileWarning className="h-4 w-4" />
            {t.scanner.prepareReport}
          </button>
        )}

        <button type="button" onClick={handleOpenFamilyAlert} className="cs-btn-secondary">
          <Bell className="h-4 w-4" />
          {t.scanner.sendFamilyAlert}
        </button>

        <a
          href="https://cybercrime.gov.in/"
          target="_blank"
          rel="noopener noreferrer"
          className="inline-flex items-center gap-1.5 text-xs font-semibold text-blue-600 hover:underline dark:text-blue-400"
        >
          cybercrime.gov.in
          <ExternalLink className="h-3.5 w-3.5" />
        </a>
      </div>

      {/* Family Alert Inline Contact Picker */}
      {contacts && (
        <div className="rounded-xl border border-slate-300 bg-slate-50 p-3.5 dark:border-slate-700 dark:bg-navy-950">
          <p className="mb-2 text-xs font-semibold text-slate-700 dark:text-slate-300">
            Select trusted contact to alert (only risk summary is shared, never raw message):
          </p>
          <div className="flex flex-wrap gap-2">
            {contacts.map((c) => (
              <button
                key={c.id}
                type="button"
                disabled={sendingAlert}
                onClick={() => handleSendAlert(c.id)}
                className="cs-btn-primary text-xs"
              >
                {c.name} ({c.relationship_label})
              </button>
            ))}
            <button type="button" onClick={() => setContacts(null)} className="cs-btn-secondary text-xs">
              {t.common.cancel}
            </button>
          </div>
          {!settings?.family_alert_enabled && (
            <p className="mt-2 text-xs text-amber-600 dark:text-amber-400">
              Enable "Family Alert" in Settings to send alerts.
            </p>
          )}
        </div>
      )}

      {alertStatus && (
        <p className="flex items-center gap-2 rounded-lg bg-emerald-500/10 px-3 py-2 text-xs font-medium text-emerald-700 dark:text-emerald-300">
          <Check className="h-4 w-4 shrink-0" />
          {alertStatus}
        </p>
      )}
      {alertError && (
        <p className="flex items-center gap-2 rounded-lg bg-red-500/10 px-3 py-2 text-xs font-medium text-red-600 dark:text-red-400">
          <AlertCircle className="h-4 w-4 shrink-0" />
          {alertError}
        </p>
      )}

      {/* Probabilistic disclaimer */}
      <p className="border-t border-slate-200 pt-3 text-xs text-slate-500 dark:border-slate-800 dark:text-slate-400">
        {t.common.disclaimerShort}
      </p>
    </div>
  );
};
