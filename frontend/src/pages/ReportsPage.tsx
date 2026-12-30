import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { Download, FileText, Plus, Trash2 } from 'lucide-react';
import api from '../services/api';
import type { IncidentReport } from '../types';
import { useApp } from '../context/AppContext';

export const ReportsPage: React.FC = () => {
  const { language, t } = useApp();
  const [reports, setReports] = useState<IncidentReport[]>([]);
  const [loading, setLoading] = useState(true);
  const [selected, setSelected] = useState<IncidentReport | null>(null);

  const loadReports = async () => {
    setLoading(true);
    try {
      const { data } = await api.get<IncidentReport[]>('/reports');
      setReports(data);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    void loadReports();
  }, []);

  const handleDownload = async (id: number, refCode: string, lang: 'en' | 'te') => {
    const resp = await api.get(`/reports/${id}/download?lang=${lang}`, { responseType: 'blob' });
    const url = window.URL.createObjectURL(new Blob([resp.data], { type: 'text/plain;charset=utf-8' }));
    const a = document.createElement('a');
    a.href = url;
    a.download = `${refCode}_${lang}.txt`;
    a.click();
    window.URL.revokeObjectURL(url);
  };

  const handleDelete = async (id: number) => {
    await api.delete(`/reports/${id}`);
    if (selected?.id === id) setSelected(null);
    await loadReports();
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div className="space-y-1">
          <div className="flex items-center gap-2.5">
            <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-amber-500/15 text-amber-600 dark:text-amber-400">
              <FileText className="h-5 w-5" />
            </div>
            <h1 className="text-2xl font-extrabold text-slate-900 dark:text-white">{t.nav.reports}</h1>
          </div>
          <p className="text-sm text-slate-600 dark:text-slate-400">{t.scammed.disclaimer}</p>
        </div>

        <Link to="/scammed" className="cs-btn-primary">
          <Plus className="h-4 w-4" />
          {t.nav.scammed}
        </Link>
      </div>

      {loading ? (
        <div className="cs-card p-10 text-center text-sm text-slate-500">{t.common.loading}</div>
      ) : reports.length === 0 ? (
        <div className="cs-card p-10 text-center space-y-3">
          <p className="text-sm text-slate-500">{t.common.noData}</p>
          <Link to="/scammed" className="cs-btn-secondary inline-flex">
            {t.scanner.prepareReport}
          </Link>
        </div>
      ) : (
        <div className="grid grid-cols-1 gap-4 lg:grid-cols-2">
          <div className="space-y-3">
            {reports.map((r) => (
              <div
                key={r.id}
                onClick={() => setSelected(r)}
                className={`cs-card cursor-pointer p-4 transition hover:border-blue-500/50 ${
                  selected?.id === r.id ? 'border-blue-500 ring-2 ring-blue-500/20' : ''
                }`}
              >
                <div className="flex items-start justify-between gap-2">
                  <div>
                    <span className="font-mono text-xs font-bold text-blue-600 dark:text-cyan-400">
                      {r.reference_code}
                    </span>
                    <h3 className="text-sm font-bold text-slate-900 dark:text-white">
                      {r.category.replace('_', ' ').toUpperCase()}
                    </h3>
                    <p className="mt-0.5 text-xs text-slate-500">
                      {r.channel} • {new Date(r.created_at).toLocaleDateString()}
                    </p>
                  </div>
                  <span className="rounded-full bg-amber-500/15 px-2.5 py-0.5 text-[11px] font-semibold uppercase text-amber-700 dark:text-amber-300">
                    {r.status.replace('_', ' ')}
                  </span>
                </div>
                <p className="mt-2 line-clamp-2 text-xs text-slate-600 dark:text-slate-300">{r.description}</p>
              </div>
            ))}
          </div>

          <div>
            {selected ? (
              <div className="cs-card sticky top-20 p-5 space-y-4">
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <span className="font-mono text-sm font-bold text-blue-600 dark:text-cyan-400">
                    {selected.reference_code}
                  </span>
                  <div className="flex flex-wrap gap-2">
                    <button type="button" onClick={() => handleDownload(selected.id, selected.reference_code, 'en')} className="cs-btn-secondary py-1.5 text-xs">
                      <Download className="h-3.5 w-3.5" /> EN
                    </button>
                    <button type="button" onClick={() => handleDownload(selected.id, selected.reference_code, 'te')} className="cs-btn-secondary py-1.5 text-xs">
                      <Download className="h-3.5 w-3.5" /> TE
                    </button>
                    <button type="button" onClick={() => handleDelete(selected.id)} className="rounded-xl border border-red-500/30 p-2 text-red-500 hover:bg-red-500/10">
                      <Trash2 className="h-3.5 w-3.5" />
                    </button>
                  </div>
                </div>
                <pre className="max-h-[420px] overflow-y-auto whitespace-pre-wrap rounded-xl bg-slate-50 p-4 font-sans text-xs leading-relaxed text-slate-800 dark:bg-navy-950 dark:text-slate-200">
                  {language === 'te' ? selected.summary_te : selected.summary_en}
                </pre>
              </div>
            ) : (
              <div className="cs-card p-8 text-center text-sm text-slate-500">
                Select a report on the left to preview and download.
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
};
