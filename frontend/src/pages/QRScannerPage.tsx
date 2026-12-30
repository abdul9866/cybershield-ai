import React, { useRef, useState } from 'react';
import { AlertCircle, AlertTriangle, QrCode, Upload } from 'lucide-react';
import api, { getApiErrorMessage } from '../services/api';
import type { ScanResult } from '../types';
import { useApp } from '../context/AppContext';
import { ScanResultCard } from '../components/ScanResultCard';

export const QRScannerPage: React.FC = () => {
  const { language, t } = useApp();
  const inputRef = useRef<HTMLInputElement>(null);
  const [file, setFile] = useState<File | null>(null);
  const [preview, setPreview] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [result, setResult] = useState<ScanResult | null>(null);

  const handleFileChange = (f: File | null) => {
    setError(null);
    setResult(null);
    if (!f) return;
    if (!['image/jpeg', 'image/jpg', 'image/png'].includes(f.type)) {
      setError('Only JPG, JPEG, and PNG images are supported.');
      return;
    }
    if (f.size > 5 * 1024 * 1024) {
      setError('Image exceeds the 5 MB limit.');
      return;
    }
    setFile(f);
    setPreview(URL.createObjectURL(f));
  };

  const handleAnalyze = async () => {
    if (!file) return;
    setError(null);
    setLoading(true);
    try {
      const formData = new FormData();
      formData.append('file', file);
      const { data } = await api.post<ScanResult>(`/scan/qr?language=${language}`, formData, {
        headers: { 'Content-Type': 'multipart/form-data' },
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
      <div className="space-y-2">
        <div className="flex items-center gap-2.5">
          <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-emerald-600/15 text-emerald-600 dark:text-emerald-400">
            <QrCode className="h-5 w-5" />
          </div>
          <h1 className="text-2xl font-extrabold text-slate-900 dark:text-white">{t.scanner.qrTitle}</h1>
        </div>
        <p className="text-sm text-slate-600 dark:text-slate-400">{t.scanner.qrSubtitle}</p>
        <div className="flex items-center gap-2 rounded-xl border border-amber-500/30 bg-amber-500/10 px-3.5 py-2.5 text-xs font-semibold text-amber-800 dark:text-amber-300">
          <AlertTriangle className="h-4 w-4 shrink-0" />
          {t.scanner.qrNotice}
        </div>
      </div>

      <div className="cs-card space-y-4 p-5 md:p-6">
        <div
          onClick={() => inputRef.current?.click()}
          onDragOver={(e) => e.preventDefault()}
          onDrop={(e) => {
            e.preventDefault();
            handleFileChange(e.dataTransfer.files?.[0] || null);
          }}
          className="flex cursor-pointer flex-col items-center justify-center gap-3 rounded-2xl border-2 border-dashed border-slate-300 bg-slate-50 px-6 py-10 text-center transition hover:border-emerald-500 dark:border-slate-700 dark:bg-navy-950/60 dark:hover:border-emerald-500"
        >
          <Upload className="h-8 w-8 text-emerald-500" />
          <p className="text-sm font-medium text-slate-700 dark:text-slate-300">{t.scanner.uploadPrompt}</p>
          {file && <p className="text-xs text-slate-500">{file.name} ({(file.size / 1024).toFixed(0)} KB)</p>}
          <input
            ref={inputRef}
            type="file"
            accept="image/jpeg,image/png"
            className="hidden"
            onChange={(e) => handleFileChange(e.target.files?.[0] || null)}
          />
        </div>

        {preview && (
          <div className="flex justify-center">
            <img src={preview} alt="Uploaded QR preview" className="max-h-60 rounded-xl border border-slate-200 bg-white p-2 dark:border-slate-700" />
          </div>
        )}

        {error && (
          <div className="flex items-center gap-2 rounded-xl bg-red-500/10 p-3 text-xs font-medium text-red-600 dark:text-red-400">
            <AlertCircle className="h-4 w-4 shrink-0" />
            {error}
          </div>
        )}

        <button type="button" onClick={handleAnalyze} disabled={!file || loading} className="cs-btn-primary">
          <QrCode className="h-4 w-4" />
          {loading ? t.scanner.analyzing : t.scanner.analyzeBtn}
        </button>
      </div>

      {result && <ScanResultCard result={result} />}
    </div>
  );
};
