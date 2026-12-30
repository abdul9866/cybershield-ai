import React, { useRef, useState } from 'react';
import {
  AlertCircle,
  Image as ImageIcon,
  Link as LinkIcon,
  MessageSquare,
  QrCode,
  ShieldAlert,
  Upload,
  X,
} from 'lucide-react';
import api, { getApiErrorMessage } from '../services/api';
import type { ScanResult } from '../types';
import { useApp } from '../context/AppContext';
import { ScanResultCard } from './ScanResultCard';

/**
 * ONE BIG CHECK BUTTON unified scanner:
 * Paste any message or website link, OR upload any screenshot/QR image.
 * Automatically routes to the right backend detector; asks gently if ambiguous.
 */
export const UnifiedScanner: React.FC = () => {
  const { language } = useApp();
  const fileRef = useRef<HTMLInputElement>(null);

  const [text, setText] = useState('');
  const [file, setFile] = useState<File | null>(null);
  const [preview, setPreview] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [ambiguousMsg, setAmbiguousMsg] = useState<string | null>(null);
  const [ambiguousOptions, setAmbiguousOptions] = useState<string[]>([]);
  const [result, setResult] = useState<ScanResult | null>(null);

  const clearFile = () => {
    setFile(null);
    setPreview(null);
    if (fileRef.current) fileRef.current.value = '';
  };

  const handleFilePick = (picked: File | null) => {
    setError(null);
    setAmbiguousMsg(null);
    setResult(null);
    if (!picked) return;
    if (!['image/jpeg', 'image/jpg', 'image/png'].includes(picked.type)) {
      setError(
        language === 'te'
          ? 'దయచేసి JPG లేదా PNG చిత్రాన్ని మాత్రమే ఎంచుకోండి.'
          : 'Please upload a JPG or PNG photo only.'
      );
      return;
    }
    if (picked.size > 5 * 1024 * 1024) {
      setError(
        language === 'te'
          ? 'చిత్రం 5 MB కంటే తక్కువ ఉండాలి.'
          : 'Please pick a photo smaller than 5 MB.'
      );
      return;
    }
    setFile(picked);
    setPreview(URL.createObjectURL(picked));
  };

  const runCheck = async (hintType: 'auto' | 'sms' | 'url' | 'image' | 'qr' = 'auto') => {
    setError(null);
    setAmbiguousMsg(null);
    setAmbiguousOptions([]);
    if (!file && text.trim().length < 3) {
      setError(
        language === 'te'
          ? 'దయచేసి అనుమానాస్పద మెసేజ్ లేదా లింక్ పేస్ట్ చేయండి, లేదా స్క్రీన్‌షాట్/QR ఫోటో పెట్టండి.'
          : 'Please paste a message or link, or upload a screenshot or QR code photo.'
      );
      return;
    }
    setLoading(true);
    try {
      const fd = new FormData();
      fd.append('hint_type', hintType);
      fd.append('language', language);
      if (file) {
        fd.append('file', file);
      } else {
        fd.append('text', text.trim());
      }
      const { data } = await api.post('/scan/smart', fd, {
        headers: { 'Content-Type': 'multipart/form-data' },
        timeout: 60000,
      });
      if (data.ambiguous) {
        setAmbiguousMsg(language === 'te' ? data.message_te : data.message_en);
        setAmbiguousOptions(data.options || []);
      } else {
        setResult(data as ScanResult);
      }
    } catch (err) {
      setError(getApiErrorMessage(err));
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-5">
      <div className="cs-card border-2 border-blue-200 p-5 md:p-6 space-y-4 dark:border-blue-500/30">
        <div className="space-y-1">
          <h2 className="flex items-center gap-2.5 text-xl font-extrabold text-slate-900 dark:text-white">
            <ShieldAlert className="h-6 w-6 text-blue-600 dark:text-cyan-400" strokeWidth={2.25} />
            {language === 'te' ? 'సందేహం ఉందా? ఇక్కడ తనిఖీ చేయండి' : 'Not sure if it is safe? Check here'}
          </h2>
          <p className="text-sm text-slate-600 dark:text-slate-400">
            {language === 'te'
              ? 'ఏదైనా మెసేజ్, లింక్ పేస్ట్ చేయండి — లేదా స్క్రీన్‌షాట్ / QR కోడ్ ఫోటో అప్‌లోడ్ చేయండి. మేము స్వయంగా గుర్తిస్తాము.'
              : 'Paste any message or link, or add a screenshot or QR photo. We pick the right check automatically.'}
          </p>
        </div>

        {/* Text area */}
        <textarea
          rows={3}
          value={text}
          onChange={(e) => {
            setText(e.target.value);
            if (file) clearFile();
          }}
          className="cs-input text-base"
          placeholder={
            language === 'te'
              ? 'అనుమానాస్పద SMS లేదా లింక్ ఇక్కడ పేస్ట్ చేయండి...'
              : 'Paste a suspicious message or website link here...'
          }
        />

        {/* Optional screenshot / QR photo upload */}
        <div className="flex flex-wrap items-center gap-3">
          <button
            type="button"
            onClick={() => fileRef.current?.click()}
            className="inline-flex items-center gap-2 rounded-2xl border-2 border-dashed border-slate-300 bg-slate-50 px-4 py-3 text-sm font-bold text-slate-700 transition hover:border-blue-500 hover:text-blue-700 dark:border-slate-700 dark:bg-navy-950 dark:text-slate-200"
          >
            <Upload className="h-5 w-5 text-blue-600" />
            {language === 'te' ? 'స్క్రీన్‌షాట్ / QR ఫోటో పెట్టండి' : 'Add Screenshot or QR Photo'}
          </button>
          <input
            ref={fileRef}
            type="file"
            accept="image/jpeg,image/png"
            className="hidden"
            onChange={(e) => handleFilePick(e.target.files?.[0] || null)}
          />
          {file && (
            <div className="inline-flex items-center gap-2 rounded-xl bg-blue-50 px-3 py-2 text-xs font-semibold text-blue-800 dark:bg-blue-950/60 dark:text-blue-200">
              <ImageIcon className="h-4 w-4" />
              <span className="max-w-[160px] truncate">{file.name}</span>
              <button type="button" onClick={clearFile} aria-label="Remove photo">
                <X className="h-4 w-4" />
              </button>
            </div>
          )}
        </div>

        {preview && (
          <img
            src={preview}
            alt="Selected photo"
            className="max-h-40 rounded-xl border border-slate-200 bg-white p-1 dark:border-slate-700"
          />
        )}

        {error && (
          <p className="flex items-center gap-2 rounded-xl bg-red-500/10 p-3 text-sm font-medium text-red-700 dark:text-red-300">
            <AlertCircle className="h-5 w-5 shrink-0" />
            {error}
          </p>
        )}

        {ambiguousMsg && (
          <div className="space-y-3 rounded-2xl border border-amber-300 bg-amber-50 p-4 dark:border-amber-700 dark:bg-amber-950/30">
            <p className="text-sm font-bold text-amber-900 dark:text-amber-200">{ambiguousMsg}</p>
            <div className="flex flex-wrap gap-2">
              {ambiguousOptions.includes('sms') && (
                <button type="button" onClick={() => void runCheck('sms')} className="cs-btn-primary">
                  <MessageSquare className="h-4 w-4" />
                  {language === 'te' ? 'ఇది మెసేజ్' : 'It is a Message'}
                </button>
              )}
              {ambiguousOptions.includes('url') && (
                <button type="button" onClick={() => void runCheck('url')} className="cs-btn-primary">
                  <LinkIcon className="h-4 w-4" />
                  {language === 'te' ? 'ఇది లింక్' : 'It is a Link'}
                </button>
              )}
              {ambiguousOptions.includes('image') && (
                <button type="button" onClick={() => void runCheck('image')} className="cs-btn-primary">
                  <ImageIcon className="h-4 w-4" />
                  {language === 'te' ? 'ఇది స్క్రీన్‌షాట్' : 'Screenshot'}
                </button>
              )}
              {ambiguousOptions.includes('qr') && (
                <button type="button" onClick={() => void runCheck('qr')} className="cs-btn-primary">
                  <QrCode className="h-4 w-4" />
                  {language === 'te' ? 'ఇది QR కోడ్' : 'QR Code'}
                </button>
              )}
            </div>
          </div>
        )}

        {/* ONE BIG CHECK BUTTON */}
        <button
          type="button"
          disabled={loading}
          onClick={() => void runCheck('auto')}
          className="flex w-full items-center justify-center gap-3 rounded-2xl bg-blue-600 px-6 py-4 text-lg font-extrabold text-white shadow-lg shadow-blue-600/20 transition hover:bg-blue-700 disabled:opacity-60 active:scale-[0.99]"
        >
          <ShieldAlert className="h-6 w-6" strokeWidth={2.5} />
          {loading
            ? language === 'te'
              ? 'తనిఖీ చేస్తోంది...'
              : 'CHECKING...'
            : language === 'te'
            ? 'ఇప్పుడే తనిఖీ చేయండి'
            : 'CHECK NOW'}
        </button>
      </div>

      {result && <ScanResultCard result={result} />}
    </div>
  );
};
