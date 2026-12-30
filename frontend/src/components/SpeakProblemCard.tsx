import React, { useEffect, useRef, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { AlertCircle, FileText, Mic, MicOff, ShieldAlert } from 'lucide-react';
import api, { getApiErrorMessage } from '../services/api';
import { useApp } from '../context/AppContext';
import type { ScanResult } from '../types';
import { ScanResultCard } from './ScanResultCard';

interface Props {
  /** Optional callback to populate an incident report form directly */
  onTranscript?: (spokenText: string) => void;
  /** Compact mode hides the standalone scan button when embedded inside a form */
  embeddedInForm?: boolean;
}

type SpeechRecCtor = new () => {
  lang: string;
  continuous: boolean;
  interimResults: boolean;
  onresult: ((ev: any) => void) | null;
  onerror: ((ev: any) => void) | null;
  onend: (() => void) | null;
  start: () => void;
  stop: () => void;
};

function getSpeechRecognition(): SpeechRecCtor | null {
  if (typeof window === 'undefined') return null;
  const w = window as any;
  return w.SpeechRecognition || w.webkitSpeechRecognition || null;
}

/**
 * Interactive 'Speak Your Problem' (Telugu & English Voice Input) module.
 * Uses the browser's FREE built-in Web Speech API (zero paid cloud APIs).
 * Gracefully falls back to a friendly message on unsupported browsers.
 */
export const SpeakProblemCard: React.FC<Props> = ({ onTranscript, embeddedInForm = false }) => {
  const { language } = useApp();
  const navigate = useNavigate();

  const supported = Boolean(getSpeechRecognition());
  const recRef = useRef<any>(null);

  const [listening, setListening] = useState(false);
  const [transcript, setTranscript] = useState('');
  const [error, setError] = useState<string | null>(null);
  const [checking, setChecking] = useState(false);
  const [scanResult, setScanResult] = useState<ScanResult | null>(null);

  useEffect(() => {
    return () => {
      try {
        recRef.current?.stop();
      } catch {
        // ignore cleanup errors
      }
    };
  }, []);

  const toggleListening = () => {
    setError(null);
    const Ctor = getSpeechRecognition();
    if (!Ctor) {
      setError(
        language === 'te'
          ? 'ఈ బ్రౌజర్‌లో వాయిస్ ఇన్‌పుట్ సపోర్ట్ లేదు. దయచేసి Chrome/Edge ఉపయోగించండి లేదా టైప్ చేయండి.'
          : 'Voice input is not supported in this browser. Please use Chrome or Edge, or type below.'
      );
      return;
    }

    if (listening) {
      recRef.current?.stop();
      setListening(false);
      return;
    }

    try {
      const rec = new Ctor();
      rec.lang = language === 'te' ? 'te-IN' : 'en-IN';
      rec.continuous = false;
      rec.interimResults = true;

      let finalCaptured = transcript;
      rec.onresult = (event: any) => {
        let interim = '';
        for (let i = event.resultIndex; i < event.results.length; i++) {
          const piece = event.results[i][0]?.transcript || '';
          if (event.results[i].isFinal) {
            finalCaptured = `${finalCaptured} ${piece}`.trim();
          } else {
            interim += piece;
          }
        }
        const combined = `${finalCaptured} ${interim}`.trim();
        setTranscript(combined);
        if (onTranscript && finalCaptured) {
          onTranscript(finalCaptured);
        }
      };

      rec.onerror = (event: any) => {
        setListening(false);
        const code = event?.error;
        if (code === 'not-allowed' || code === 'service-not-allowed') {
          setError(
            language === 'te'
              ? 'మైక్రోఫోన్ అనుమతి ఇవ్వలేదు. బ్రౌజర్‌లో మైక్ అనుమతించండి.'
              : 'Microphone permission was denied. Please allow microphone access in your browser.'
          );
        } else if (code === 'no-speech') {
          setError(
            language === 'te'
              ? 'మాట వినిపించలేదు. మళ్లీ ప్రయత్నించండి.'
              : 'No speech detected. Please tap the mic and speak clearly.'
          );
        } else {
          setError(
            language === 'te'
              ? 'వాయిస్ గుర్తించడంలో సమస్య వచ్చింది. దయచేసి మళ్లీ ప్రయత్నించండి లేదా టైప్ చేయండి.'
              : 'Could not recognize voice right now. Please try again or type your message.'
          );
        }
      };

      rec.onend = () => {
        setListening(false);
      };

      recRef.current = rec;
      setListening(true);
      rec.start();
    } catch {
      setListening(false);
      setError(
        language === 'te'
          ? 'మైక్రోఫోన్ ప్రారంభించడంలో సమస్య వచ్చింది.'
          : 'Could not start the microphone on this device.'
      );
    }
  };

  const handleCheckSpoken = async () => {
    if (transcript.trim().length < 3) return;
    setError(null);
    setChecking(true);
    try {
      const fd = new FormData();
      fd.append('text', transcript.trim());
      fd.append('hint_type', 'sms');
      fd.append('language', language);
      const { data } = await api.post('/scan/smart', fd, {
        headers: { 'Content-Type': 'multipart/form-data' },
      });
      if (!data.ambiguous) {
        setScanResult(data as ScanResult);
      }
    } catch (err) {
      setError(getApiErrorMessage(err));
    } finally {
      setChecking(false);
    }
  };

  return (
    <div className="space-y-4">
      <div className="cs-card border-2 border-indigo-200 bg-gradient-to-br from-indigo-50/70 to-white p-5 dark:border-indigo-500/30 dark:from-indigo-950/30 dark:to-navy-900">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div className="flex items-start gap-3">
            <div
              className={`flex h-12 w-12 shrink-0 items-center justify-center rounded-2xl text-white shadow-md transition ${
                listening ? 'animate-pulse bg-red-600' : 'bg-indigo-600'
              }`}
            >
              {listening ? <MicOff className="h-6 w-6" strokeWidth={2.4} /> : <Mic className="h-6 w-6" strokeWidth={2.4} />}
            </div>
            <div>
              <h3 className="text-base font-extrabold text-slate-900 dark:text-white">
                {language === 'te' ? 'మీ సమస్యను మాట్లాడండి' : 'Speak Your Problem'}
              </h3>
              <p className="text-xs text-slate-600 dark:text-slate-400">
                {language === 'te'
                  ? 'మైక్ బటన్ నొక్కి తెలుగులో లేదా ఇంగ్లీష్‌లో ఏమి జరిగిందో చెప్పండి.'
                  : 'Tap the mic and explain what happened in Telugu or English.'}
              </p>
            </div>
          </div>

          <button
            type="button"
            onClick={toggleListening}
            className={`inline-flex items-center gap-2 rounded-2xl px-5 py-3 text-sm font-extrabold text-white shadow-md transition active:scale-95 ${
              listening ? 'bg-red-600 hover:bg-red-700' : 'bg-indigo-600 hover:bg-indigo-700'
            }`}
          >
            {listening ? <MicOff className="h-5 w-5" /> : <Mic className="h-5 w-5" />}
            <span>
              {listening
                ? language === 'te'
                  ? 'ఆపండి'
                  : 'Stop Listening'
                : language === 'te'
                ? 'మాట్లాడటం మొదలు పెట్టండి'
                : 'Start Speaking'}
            </span>
          </button>
        </div>

        {/* Editable transcript box */}
        <div className="mt-4 space-y-3">
          <textarea
            rows={2}
            value={transcript}
            onChange={(e) => {
              setTranscript(e.target.value);
              if (onTranscript) onTranscript(e.target.value);
            }}
            className="cs-input text-sm"
            placeholder={
              language === 'te'
                ? 'మీరు మాట్లాడిన విషయాలు ఇక్కడ కనిపిస్తాయి (లేదా టైప్ చేయండి)...'
                : 'Your spoken words appear here (you can also edit or type)...'
            }
          />

          {!supported && (
            <p className="text-xs font-medium text-amber-700 dark:text-amber-300">
              {language === 'te'
                ? 'గమనిక: Chrome / Edge బ్రౌజర్‌లో వాయిస్ ఇన్‌పుట్ ఉత్తమంగా పని చేస్తుంది.'
                : 'Tip: Browser voice input works best in Chrome or Edge.'}
            </p>
          )}

          {error && (
            <p className="flex items-center gap-2 rounded-xl bg-red-500/10 p-2.5 text-xs font-medium text-red-700 dark:text-red-300">
              <AlertCircle className="h-4 w-4 shrink-0" />
              {error}
            </p>
          )}

          {!embeddedInForm && transcript.trim().length >= 3 && (
            <div className="flex flex-wrap gap-2">
              <button
                type="button"
                disabled={checking}
                onClick={() => void handleCheckSpoken()}
                className="cs-btn-primary text-sm"
              >
                <ShieldAlert className="h-4 w-4" />
                {checking
                  ? language === 'te'
                    ? 'తనిఖీ చేస్తోంది...'
                    : 'Checking...'
                  : language === 'te'
                  ? 'ఇది మోసమా అని తనిఖీ చేయండి'
                  : 'Check If This Is a Scam'}
              </button>
              <button
                type="button"
                onClick={() => navigate('/scammed', { state: { prefillDescription: transcript.trim() } })}
                className="cs-btn-secondary text-sm"
              >
                <FileText className="h-4 w-4" />
                {language === 'te' ? 'ఫిర్యాదు ముసాయిదా తయారు చేయండి' : 'Draft Report'}
              </button>
            </div>
          )}

          <p className="text-[11px] text-slate-500 dark:text-slate-400">
            {language === 'te'
              ? 'మీ బ్రౌజర్ ఉచిత వాయిస్ సేవను ఉపయోగిస్తుంది — చెల్లింపు బాహ్య API లేదు. మీ సమాచారం అనుమతి లేకుండా పంపబడదు.'
              : 'Uses your browser’s free built-in speech recognition (no paid external API). Accuracy depends on browser & mic support.'}
          </p>
        </div>
      </div>

      {scanResult && <ScanResultCard result={scanResult} />}
    </div>
  );
};
