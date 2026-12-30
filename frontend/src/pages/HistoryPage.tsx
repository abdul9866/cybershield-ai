import React, { useCallback, useEffect, useState } from 'react';
import { ChevronLeft, ChevronRight, Eye, History, Search, Trash2, X } from 'lucide-react';
import api from '../services/api';
import type { RiskLevel, ScanType } from '../types';
import { useApp } from '../context/AppContext';
import { RiskBadge } from '../components/RiskBadge';

interface HistoryItem {
  id: number;
  scan_type: ScanType;
  input_summary: string;
  extracted_text?: string;
  risk_score: number;
  risk_level: RiskLevel;
  scam_category: string;
  scam_category_label_en: string;
  scam_category_label_te: string;
  model_confidence: number;
  model_name: string;
  explanation_en: string;
  explanation_te: string;
  recommendation_en: string;
  recommendation_te: string;
  created_at: string;
}

export const HistoryPage: React.FC = () => {
  const { language, t } = useApp();
  const [items, setItems] = useState<HistoryItem[]>([]);
  const [total, setTotal] = useState(0);
  const [page, setPage] = useState(1);
  const [totalPages, setTotalPages] = useState(1);
  const [search, setSearch] = useState('');
  const [riskFilter, setRiskFilter] = useState('');
  const [typeFilter, setTypeFilter] = useState('');
  const [loading, setLoading] = useState(true);
  const [selected, setSelected] = useState<HistoryItem | null>(null);

  const loadHistory = useCallback(async () => {
    setLoading(true);
    try {
      const params: Record<string, any> = { page, page_size: 10 };
      if (search.trim()) params.search = search.trim();
      if (riskFilter) params.risk_level = riskFilter;
      if (typeFilter) params.scan_type = typeFilter;
      const { data } = await api.get('/history', { params });
      setItems(data.items);
      setTotal(data.total);
      setTotalPages(data.total_pages);
    } finally {
      setLoading(false);
    }
  }, [page, search, riskFilter, typeFilter]);

  useEffect(() => {
    void loadHistory();
  }, [loadHistory]);

  const handleDelete = async (id: number) => {
    await api.delete(`/history/${id}`);
    if (selected?.id === id) setSelected(null);
    await loadHistory();
  };

  const handleClearAll = async () => {
    if (!window.confirm(t.history.confirmClear)) return;
    await api.delete('/history');
    setSelected(null);
    setPage(1);
    await loadHistory();
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div className="space-y-1">
          <div className="flex items-center gap-2.5">
            <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-blue-600/15 text-blue-600 dark:text-blue-400">
              <History className="h-5 w-5" />
            </div>
            <h1 className="text-2xl font-extrabold text-slate-900 dark:text-white">{t.history.title}</h1>
          </div>
          <p className="text-sm text-slate-600 dark:text-slate-400">
            {t.history.subtitle} ({total})
          </p>
        </div>

        {total > 0 && (
          <button type="button" onClick={handleClearAll} className="cs-btn-secondary text-xs text-red-600 dark:text-red-400">
            <Trash2 className="h-3.5 w-3.5" />
            {t.history.clearAll}
          </button>
        )}
      </div>

      {/* Filters */}
      <div className="cs-card grid grid-cols-1 gap-3 p-4 sm:grid-cols-4">
        <div className="relative sm:col-span-2">
          <Search className="absolute left-3 top-3 h-4 w-4 text-slate-400" />
          <input
            type="text"
            value={search}
            onChange={(e) => {
              setPage(1);
              setSearch(e.target.value);
            }}
            className="cs-input pl-9"
            placeholder={t.common.search}
          />
        </div>
        <select
          value={typeFilter}
          onChange={(e) => {
            setPage(1);
            setTypeFilter(e.target.value);
          }}
          className="cs-input"
        >
          <option value="">{t.history.filterType}: {t.common.all}</option>
          <option value="sms">SMS</option>
          <option value="url">URL</option>
          <option value="image">Image (OCR)</option>
          <option value="qr">UPI QR</option>
        </select>
        <select
          value={riskFilter}
          onChange={(e) => {
            setPage(1);
            setRiskFilter(e.target.value);
          }}
          className="cs-input"
        >
          <option value="">{t.history.filterRisk}: {t.common.all}</option>
          <option value="HIGH">{t.common.high}</option>
          <option value="MEDIUM">{t.common.medium}</option>
          <option value="LOW">{t.common.low}</option>
        </select>
      </div>

      {/* History Table */}
      <div className="cs-card overflow-hidden">
        {loading ? (
          <div className="p-10 text-center text-sm text-slate-500">{t.common.loading}</div>
        ) : items.length === 0 ? (
          <div className="p-10 text-center text-sm text-slate-500">{t.common.noData}</div>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-left text-sm">
              <thead className="border-b border-slate-200 bg-slate-50 text-xs uppercase text-slate-500 dark:border-slate-800 dark:bg-navy-950/60 dark:text-slate-400">
                <tr>
                  <th className="px-4 py-3">Type</th>
                  <th className="px-4 py-3">{t.dashboard.item}</th>
                  <th className="px-4 py-3">{t.dashboard.riskLevel}</th>
                  <th className="px-4 py-3">{t.common.category}</th>
                  <th className="px-4 py-3">{t.dashboard.date}</th>
                  <th className="px-4 py-3 text-right">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100 dark:divide-slate-800/70">
                {items.map((item) => (
                  <tr key={item.id} className="hover:bg-slate-50 dark:hover:bg-navy-850/40">
                    <td className="px-4 py-3">
                      <span className="rounded bg-slate-100 px-2 py-0.5 text-[11px] font-bold uppercase text-slate-700 dark:bg-navy-800 dark:text-slate-200">
                        {item.scan_type}
                      </span>
                    </td>
                    <td className="max-w-[240px] truncate px-4 py-3 text-xs font-medium text-slate-800 dark:text-slate-200">
                      {item.input_summary}
                    </td>
                    <td className="px-4 py-3">
                      <RiskBadge level={item.risk_level} />
                      <span className="ml-1.5 font-mono text-xs text-slate-500">{item.risk_score}</span>
                    </td>
                    <td className="px-4 py-3 text-xs text-slate-600 dark:text-slate-300">
                      {language === 'te' ? item.scam_category_label_te : item.scam_category_label_en}
                    </td>
                    <td className="whitespace-nowrap px-4 py-3 text-xs text-slate-500">
                      {new Date(item.created_at).toLocaleDateString()}
                    </td>
                    <td className="px-4 py-3 text-right">
                      <div className="inline-flex gap-1.5">
                        <button
                          type="button"
                          onClick={() => setSelected(item)}
                          className="rounded-lg p-1.5 text-blue-600 hover:bg-blue-500/10 dark:text-blue-400"
                          title="View Details"
                        >
                          <Eye className="h-4 w-4" />
                        </button>
                        <button
                          type="button"
                          onClick={() => handleDelete(item.id)}
                          className="rounded-lg p-1.5 text-red-500 hover:bg-red-500/10"
                          title="Delete"
                        >
                          <Trash2 className="h-4 w-4" />
                        </button>
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}

        {/* Pagination */}
        {totalPages > 1 && (
          <div className="flex items-center justify-between border-t border-slate-200 px-4 py-3 text-xs dark:border-slate-800">
            <span className="text-slate-500">
              {t.history.page} {page} / {totalPages}
            </span>
            <div className="flex gap-2">
              <button type="button" disabled={page <= 1} onClick={() => setPage((p) => p - 1)} className="cs-btn-secondary py-1.5 px-2.5 text-xs">
                <ChevronLeft className="h-3.5 w-3.5" /> {t.history.prev}
              </button>
              <button type="button" disabled={page >= totalPages} onClick={() => setPage((p) => p + 1)} className="cs-btn-secondary py-1.5 px-2.5 text-xs">
                {t.history.next} <ChevronRight className="h-3.5 w-3.5" />
              </button>
            </div>
          </div>
        )}
      </div>

      {/* Detail Modal */}
      {selected && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/60 p-4 backdrop-blur-sm">
          <div className="cs-card max-h-[85vh] w-full max-w-2xl overflow-y-auto p-6 space-y-4">
            <div className="flex items-start justify-between gap-4">
              <div>
                <RiskBadge level={selected.risk_level} size="md" />
                <h2 className="mt-2 text-lg font-bold text-slate-900 dark:text-white">
                  {language === 'te' ? selected.scam_category_label_te : selected.scam_category_label_en}
                </h2>
                <p className="text-xs text-slate-500">
                  {selected.model_name} • Score: {selected.risk_score}/100 • Confidence: {Math.round(selected.model_confidence * 100)}%
                </p>
              </div>
              <button type="button" onClick={() => setSelected(null)} className="rounded-lg p-1 text-slate-500 hover:bg-slate-200 dark:hover:bg-navy-800">
                <X className="h-5 w-5" />
              </button>
            </div>

            <div className="rounded-xl bg-slate-50 p-3 text-xs text-slate-700 dark:bg-navy-950 dark:text-slate-300">
              <p className="mb-1 font-semibold uppercase text-slate-500">Scanned Content</p>
              <p className="whitespace-pre-wrap">{selected.extracted_text || selected.input_summary}</p>
            </div>

            <div>
              <h3 className="text-xs font-bold uppercase text-slate-500">{t.common.reasons}</h3>
              <p className="mt-1 text-sm text-slate-700 dark:text-slate-300">
                {language === 'te' ? selected.explanation_te : selected.explanation_en}
              </p>
            </div>

            <div className="rounded-xl bg-blue-500/10 p-3.5 text-sm text-slate-700 dark:text-slate-200">
              <h3 className="mb-1 text-xs font-bold uppercase text-blue-600 dark:text-blue-400">{t.common.recommendedAction}</h3>
              <p>{language === 'te' ? selected.recommendation_te : selected.recommendation_en}</p>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
