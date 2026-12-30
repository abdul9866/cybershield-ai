import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import {
  AlertCircle,
  AlertTriangle,
  Bell,
  Check,
  Cpu,
  ExternalLink,
  FileWarning,
  Info,
  OctagonAlert,
  QrCode,
  ShieldCheck,
  Square,
  Volume2,
} from 'lucide-react';
import type { ScanResult, TrustedContact } from '../types';
import { useApp } from '../context/AppContext';
import { RiskScoreGauge } from './RiskBadge';
import { EmergencyCallBar } from './EmergencyCallBar';
import api, { getApiErrorMessage } from '../services/api';

interface Props {
  result: ScanResult;
}

export const ScanResultCard: React.FC<Props> = ({ result }) => {
  const { language, t, settings, presentationMode, setPresentationMode } = useApp();
  const navigate = useNavigate();

  const [contacts, setContacts] = useState<TrustedContact[] | null>(null);
  const [alertStatus, setAlertStatus] = useState<string | null>(null);
  const [alertError, setAlertError] = useState<string | null>(null);
  const [sendingAlert, setSendingAlert] = useState(false);

  // Text-to-Speech (Listen / Stop) state
  const [isSpeaking, setIsSpeaking] = useState(false);
  const [ttsNotice, setTtsNotice] = useState<string | null>(null);

  useEffect(() => {
    return () => {
      if (typeof window !== 'undefined' && 'speechSynthesis' in window) {
        window.speechSynthesis.cancel();
      }
    };
  }, [result]);

  const isSimple = presentationMode === 'simple';
  const explanation = language === 'te' ? result.explanation_te : result.explanation_en;
  const recommendation = language === 'te' ? result.recommendation_te : result.recommendation_en;
  const catLabel = language === 'te' ? result.scam_category_label_te : result.scam_category_label_en;
  const isUpi = result.extracted_details?.qr_payload_type === 'upi';

  // Traffic-light fraud result messaging (mandatory requirement §2)
  const traffic =
    result.risk_level === 'HIGH'
      ? {
          bg: 'bg-red-600 text-white',
          border: 'border-red-600',
          icon: OctagonAlert,
          headlineEn: "STOP! Don't pay. Don't share OTP.",
          headlineTe: 'ఆగండి! డబ్బు పంపవద్దు. OTP చెప్పవద్దు.',
          simpleActionEn: 'Block this sender. Do not click any link. Call 1930 or someone you trust.',
          simpleActionTe: 'ఈ నంబర్‌ను బ్లాక్ చేయండి. లింక్ నొక్కవద్దు. 1930 లేదా కుటుంబ సభ్యులకు కాల్ చేయండి.',
        }
      : result.risk_level === 'MEDIUM'
      ? {
          bg: 'bg-amber-500 text-slate-950',
          border: 'border-amber-500',
          icon: AlertTriangle,
          headlineEn: 'Be careful. Ask someone you trust first.',
          headlineTe: 'జాగ్రత్తగా ఉండండి. ముందుగా మీకు నమ్మకమైన వారిని అడగండి.',
          simpleActionEn: 'Do not rush. Check directly with your bank or family before replying.',
          simpleActionTe: 'తొందరపడవద్దు. సమాధానం ఇచ్చే ముందు మీ బ్యాంక్ లేదా కుటుంబంతో నిర్ధారించుకోండి.',
        }
      : {
          bg: 'bg-emerald-600 text-white',
          border: 'border-emerald-600',
          icon: ShieldCheck,
          headlineEn: 'No known warning signs found. Still be careful.',
          headlineTe: 'తెలిసిన ప్రమాద సంకేతాలు కనిపించలేదు. అయినా జాగ్రత్తగా ఉండండి.',
          simpleActionEn: 'No tool can guarantee 100% safety. Never share OTP, PIN, or CVV.',
          simpleActionTe: 'ఏ యాప్ కూడా 100% భద్రతకు హామీ ఇవ్వలేదు. ఎవరికీ OTP, PIN, CVV చెప్పవద్దు.',
        };

  const TrafficIcon = traffic.icon;

  // Browser Text-to-Speech (Telugu / English) — NEVER auto-plays!
  const handleToggleSpeech = () => {
    setTtsNotice(null);
    if (typeof window === 'undefined' || !('speechSynthesis' in window)) {
      setTtsNotice(
        language === 'te'
          ? 'మీ బ్రౌజర్‌లో వాయిస్ రీడింగ్ అందుబాటులో లేదు.'
          : 'Voice reading is not supported in this browser.'
      );
      return;
    }
    const synth = window.speechSynthesis;
    if (isSpeaking) {
      synth.cancel();
      setIsSpeaking(false);
      return;
    }
    synth.cancel();

    const headline = language === 'te' ? traffic.headlineTe : traffic.headlineEn;
    const actionText = isSimple
      ? language === 'te'
        ? traffic.simpleActionTe
        : traffic.simpleActionEn
      : recommendation;
    const fullText = `${headline}. ${catLabel}. ${explanation}. ${actionText}`;

    const utterance = new SpeechSynthesisUtterance(fullText);
    const voices = synth.getVoices();
    const targetPrefix = language === 'te' ? 'te' : 'en';
    const matchedVoice =
      voices.find((v) => v.lang.toLowerCase().startsWith(language === 'te' ? 'te-in' : 'en-in')) ||
      voices.find((v) => v.lang.toLowerCase().startsWith(targetPrefix));

    utterance.lang = language === 'te' ? 'te-IN' : 'en-IN';
    if (matchedVoice) {
      utterance.voice = matchedVoice;
    } else if (language === 'te') {
      setTtsNotice(
        'ఈ పరికరంలో తెలుగు వాయిస్ ప్యాక్ లేదు; సిస్టమ్ డిఫాల్ట్ వాయిస్‌తో ప్రయత్నిస్తున్నాము. (No Telugu voice found on this device — trying browser default.)'
      );
    }
    utterance.rate = 0.92;
    utterance.onend = () => setIsSpeaking(false);
    utterance.onerror = () => {
      setIsSpeaking(false);
      setTtsNotice(
        language === 'te'
          ? 'వాయిస్ ప్లే చేయడం సాధ్యపడలేదు. దయచేసి పైన ఉన్న టెక్స్ట్ చదవండి.'
          : 'Could not play audio on this device. Please read the summary above.'
      );
    };
    setIsSpeaking(true);
    synth.speak(utterance);
  };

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

  return (
    <div className={`cs-card overflow-hidden border-2 ${traffic.border}`}>
      {/* TRAFFIC-LIGHT BANNER (Prominent, Accessible, High Contrast) */}
      <div className={`${traffic.bg} p-5 md:p-6`}>
        <div className="flex flex-col items-start gap-4 sm:flex-row sm:items-center sm:justify-between">
          <div className="flex items-start gap-4">
            <div className="flex h-16 w-16 shrink-0 items-center justify-center rounded-2xl bg-black/15">
              <TrafficIcon className="h-10 w-10" strokeWidth={2.5} />
            </div>
            <div className="space-y-1">
              <span className="inline-block rounded-full bg-black/20 px-3 py-0.5 text-xs font-extrabold uppercase tracking-wider">
                {result.risk_level === 'HIGH'
                  ? language === 'te'
                    ? 'అధిక ప్రమాదం'
                    : 'HIGH RISK'
                  : result.risk_level === 'MEDIUM'
                  ? language === 'te'
                    ? 'మధ్యస్థ ప్రమాదం'
                    : 'MEDIUM RISK'
                  : language === 'te'
                  ? 'తక్కువ ప్రమాదం'
                  : 'LOW RISK'}
              </span>
              <h3 className="text-xl font-extrabold leading-snug md:text-2xl">
                {language === 'te' ? traffic.headlineTe : traffic.headlineEn}
              </h3>
              <p className="text-sm font-medium opacity-95">{catLabel}</p>
            </div>
          </div>

          {/* BIG LISTEN / STOP BUTTON (User-triggered TTS) */}
          <button
            type="button"
            onClick={handleToggleSpeech}
            className="inline-flex shrink-0 items-center gap-2 rounded-2xl bg-white px-5 py-3 text-sm font-extrabold text-slate-900 shadow-lg transition hover:bg-slate-100 active:scale-95"
          >
            {isSpeaking ? (
              <>
                <Square className="h-5 w-5 fill-red-600 text-red-600" strokeWidth={2.2} />
                <span>{language === 'te' ? 'ఆపండి' : 'Stop'}</span>
              </>
            ) : (
              <>
                <Volume2 className="h-5 w-5 text-blue-600" strokeWidth={2.4} />
                <span>{language === 'te' ? 'వినండి' : 'Listen'}</span>
              </>
            )}
          </button>
        </div>
      </div>

      <div className="space-y-5 p-5 md:p-6">
        {ttsNotice && (
          <p className="flex items-start gap-2 rounded-xl bg-amber-500/10 p-3 text-xs font-medium text-amber-800 dark:text-amber-200">
            <Info className="mt-0.5 h-4 w-4 shrink-0" />
            <span>{ttsNotice}</span>
          </p>
        )}

        {/* SIMPLE vs ADVANCED MODE SWITCH */}
        <div className="flex flex-wrap items-center justify-between gap-2 rounded-xl border border-slate-200 bg-slate-50 px-3 py-2 dark:border-slate-800 dark:bg-navy-950/60">
          <span className="text-xs font-semibold text-slate-600 dark:text-slate-300">
            {language === 'te' ? 'వీక్షణ మోడ్:' : 'View Mode:'}
          </span>
          <div className="inline-flex rounded-xl border border-slate-200 bg-white p-0.5 dark:border-slate-700 dark:bg-navy-900">
            <button
              type="button"
              onClick={() => setPresentationMode('simple')}
              className={`rounded-lg px-3 py-1.5 text-xs font-bold transition ${
                isSimple ? 'bg-blue-600 text-white' : 'text-slate-600 dark:text-slate-300'
              }`}
            >
              {language === 'te' ? 'సాధారణ మోడ్' : 'Simple Mode'}
            </button>
            <button
              type="button"
              onClick={() => setPresentationMode('advanced')}
              className={`rounded-lg px-3 py-1.5 text-xs font-bold transition ${
                !isSimple ? 'bg-blue-600 text-white' : 'text-slate-600 dark:text-slate-300'
              }`}
            >
              {language === 'te' ? 'అడ్వాన్స్‌డ్ మోడ్' : 'Advanced Mode'}
            </button>
          </div>
        </div>

        {/* UPI QR Payee Details (shown in BOTH modes because users must verify payee!) */}
        {isUpi && (
          <div className="rounded-xl border border-cyan-500/30 bg-cyan-500/5 p-4">
            <h4 className="mb-3 flex items-center gap-2 text-sm font-bold text-cyan-800 dark:text-cyan-300">
              <QrCode className="h-5 w-5" />
              {language === 'te' ? 'చెల్లింపు వివరాలు (చెల్లింపు జరగదు)' : 'Who You Would Pay (No Payment Sent)'}
            </h4>
            <div className="grid grid-cols-1 gap-3 text-sm sm:grid-cols-2">
              <div>
                <span className="text-xs text-slate-500 dark:text-slate-400">{t.scanner.payeeName}</span>
                <p className="font-bold text-slate-900 dark:text-white">
                  {result.extracted_details.payee_name || 'Not specified'}
                </p>
              </div>
              <div>
                <span className="text-xs text-slate-500 dark:text-slate-400">{t.scanner.upiId}</span>
                <p className="font-mono font-bold text-slate-900 dark:text-white">
                  {result.extracted_details.upi_id || 'Missing'}
                </p>
              </div>
              <div>
                <span className="text-xs text-slate-500 dark:text-slate-400">{t.scanner.amount}</span>
                <p className="font-bold text-slate-900 dark:text-white">
                  {result.extracted_details.amount
                    ? `${result.extracted_details.currency || 'INR'} ${Number(result.extracted_details.amount).toLocaleString()}`
                    : t.scanner.openMode}
                </p>
              </div>
            </div>
          </div>
        )}

        {/* SIMPLE MODE: Plain, short, non-technical action */}
        {isSimple ? (
          <div className="space-y-4">
            <div className="rounded-2xl border border-slate-200 bg-slate-50 p-4 dark:border-slate-800 dark:bg-navy-950/60">
              <h4 className="mb-1 text-sm font-bold text-slate-900 dark:text-white">
                {language === 'te' ? 'ఇప్పుడు ఏమి చేయాలి?' : 'What you should do now'}
              </h4>
              <p className="text-base leading-relaxed text-slate-800 dark:text-slate-200">
                {language === 'te' ? traffic.simpleActionTe : traffic.simpleActionEn}
              </p>
            </div>
            {result.scan_type === 'image' && result.extracted_text && (
              <div className="rounded-xl border border-slate-200 bg-white p-3.5 text-sm dark:border-slate-800 dark:bg-navy-950">
                <p className="mb-1 text-xs font-bold text-slate-500">{t.scanner.extractedText}</p>
                <p className="whitespace-pre-wrap text-slate-800 dark:text-slate-200">{result.extracted_text}</p>
              </div>
            )}
          </div>
        ) : (
          /* ADVANCED MODE: Full technical details, ML model, confidence & weights */
          <div className="space-y-4">
            <div className="grid grid-cols-1 gap-4 rounded-xl bg-slate-50 p-4 sm:grid-cols-2 dark:bg-navy-950/70">
              <div className="space-y-1">
                <p className="flex items-center gap-1.5 text-xs font-semibold text-slate-500">
                  <Cpu className="h-4 w-4" />
                  {t.common.modelUsed}
                </p>
                <p className="text-sm font-bold text-slate-900 dark:text-white">{result.model_name}</p>
                <p className="text-xs text-slate-500">
                  Inference: {result.inference_ms.toFixed(1)} ms • {t.common.modelConfidence}:{' '}
                  <strong>{Math.round(result.model_confidence * 100)}%</strong>
                </p>
              </div>
              <div>
                <p className="text-xs font-semibold uppercase tracking-wide text-slate-500">
                  {t.common.riskScore}
                </p>
                <RiskScoreGauge score={result.risk_score} level={result.risk_level} />
              </div>
            </div>

            <div className="space-y-1.5">
              <h4 className="text-sm font-bold text-slate-900 dark:text-white">{t.common.reasons}</h4>
              <p className="text-sm leading-relaxed text-slate-700 dark:text-slate-300">{explanation}</p>
            </div>

            {result.suspicious_keywords && result.suspicious_keywords.length > 0 && (
              <div className="flex flex-wrap gap-2">
                {result.suspicious_keywords.map((kw, idx) => (
                  <span
                    key={`${kw}-${idx}`}
                    className="rounded-lg border border-red-500/25 bg-red-500/10 px-2.5 py-1 font-mono text-xs font-semibold text-red-700 dark:text-red-300"
                  >
                    {kw}
                  </span>
                ))}
              </div>
            )}

            {result.indicators && result.indicators.length > 0 && (
              <div className="space-y-2">
                {result.indicators.map((ind, idx) => (
                  <div
                    key={`${ind.name}-${idx}`}
                    className="flex items-start justify-between gap-3 rounded-xl border border-slate-200 bg-slate-50/70 px-3.5 py-2.5 text-sm dark:border-slate-800 dark:bg-navy-950/60"
                  >
                    <span>{language === 'te' ? ind.description_te : ind.description_en}</span>
                    {ind.weight > 0 && (
                      <span className="shrink-0 rounded-md bg-slate-200 px-2 py-0.5 font-mono text-xs font-bold dark:bg-navy-800">
                        +{ind.weight}
                      </span>
                    )}
                  </div>
                ))}
              </div>
            )}

            <div className="rounded-xl border border-blue-500/25 bg-blue-500/5 p-4">
              <h4 className="mb-1 flex items-center gap-2 text-sm font-bold text-blue-700 dark:text-blue-300">
                <ShieldCheck className="h-4 w-4" />
                {t.common.recommendedAction}
              </h4>
              <p className="text-sm leading-relaxed text-slate-700 dark:text-slate-300">{recommendation}</p>
            </div>
          </div>
        )}

        {/* PROMINENT EMERGENCY BUTTONS (CALL 1930 + CALL FAMILY) */}
        <EmergencyCallBar showFamily />

        {/* Secondary Actions */}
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
              className="cs-btn-secondary border-red-300 text-red-700 hover:bg-red-50 dark:border-red-800 dark:text-red-300"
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

        {/* Inline Family Alert Picker */}
        {contacts && (
          <div className="rounded-xl border border-slate-300 bg-slate-50 p-3.5 dark:border-slate-700 dark:bg-navy-950">
            <p className="mb-2 text-xs font-semibold text-slate-700 dark:text-slate-300">
              Select trusted contact to alert (only high-level warning is sent, never raw message):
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
                Enable "Family Alert" in Settings first.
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

        <p className="border-t border-slate-200 pt-3 text-xs text-slate-500 dark:border-slate-800 dark:text-slate-400">
          {t.common.disclaimerShort}
        </p>
      </div>
    </div>
  );
};
