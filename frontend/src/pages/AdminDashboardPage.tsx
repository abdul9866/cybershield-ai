import React, { useEffect, useState } from 'react';
import {
  Bar,
  BarChart,
  CartesianGrid,
  Legend,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import {
  Activity,
  Cpu,
  FileText,
  LayoutDashboard,
  ShieldAlert,
  Users,
} from 'lucide-react';
import api from '../services/api';
import { useApp } from '../context/AppContext';
import { RiskBadge } from '../components/RiskBadge';

export const AdminDashboardPage: React.FC = () => {
  const { t } = useApp();
  const [summary, setSummary] = useState<any>(null);
  const [analytics, setAnalytics] = useState<any>(null);
  const [models, setModels] = useState<any>(null);
  const [users, setUsers] = useState<any[]>([]);
  const [reports, setReports] = useState<any[]>([]);
  const [auditLogs, setAuditLogs] = useState<any[]>([]);
  const [activeTab, setActiveTab] = useState<'overview' | 'users' | 'reports' | 'models' | 'audit'>('overview');
  const [loading, setLoading] = useState(true);

  const loadAll = async () => {
    setLoading(true);
    try {
      const [dash, ana, mp, us, rp, al] = await Promise.all([
        api.get('/admin/dashboard'),
        api.get('/admin/analytics?days=14'),
        api.get('/admin/model-performance'),
        api.get('/admin/users'),
        api.get('/admin/reports'),
        api.get('/admin/audit-logs'),
      ]);
      setSummary(dash.data);
      setAnalytics(ana.data);
      setModels(mp.data);
      setUsers(us.data.users || []);
      setReports(rp.data.reports || []);
      setAuditLogs(al.data.logs || []);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    void loadAll();
  }, []);

  const toggleUserStatus = async (userId: number, currentActive: boolean) => {
    await api.patch(`/admin/users/${userId}`, { is_active: !currentActive });
    await loadAll();
  };

  const updateReportStatus = async (reportId: number, status: 'draft' | 'saved' | 'ready_to_file') => {
    await api.patch(`/admin/reports/${reportId}`, { status });
    await loadAll();
  };

  if (loading) {
    return (
      <div className="flex h-64 items-center justify-center">
        <div className="h-8 w-8 animate-spin rounded-full border-4 border-blue-500 border-t-transparent" />
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div className="space-y-1">
        <div className="flex items-center gap-2.5">
          <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-indigo-600/15 text-indigo-600 dark:text-indigo-400">
            <LayoutDashboard className="h-5 w-5" />
          </div>
          <h1 className="text-2xl font-extrabold text-slate-900 dark:text-white">{t.admin.title}</h1>
        </div>
        <p className="text-sm text-slate-600 dark:text-slate-400">{t.admin.subtitle}</p>
      </div>

      {/* KPI Row */}
      <div className="grid grid-cols-2 gap-4 lg:grid-cols-6">
        {[
          { label: t.admin.totalUsers, val: summary?.total_users ?? 0, icon: Users, color: 'text-blue-500' },
          { label: t.admin.totalScans, val: summary?.total_scans ?? 0, icon: Activity, color: 'text-cyan-500' },
          { label: t.admin.highRisk, val: summary?.high_risk_detections ?? 0, icon: ShieldAlert, color: 'text-red-500' },
          { label: t.admin.medRisk, val: summary?.medium_risk_detections ?? 0, icon: ShieldAlert, color: 'text-amber-500' },
          { label: t.admin.lowRisk, val: summary?.low_risk_detections ?? 0, icon: ShieldAlert, color: 'text-emerald-500' },
          { label: t.admin.reports, val: summary?.total_reports ?? 0, icon: FileText, color: 'text-indigo-500' },
        ].map((k) => {
          const Icon = k.icon;
          return (
            <div key={k.label} className="cs-card p-4">
              <div className="flex items-center justify-between">
                <span className="text-[11px] font-semibold uppercase text-slate-500">{k.label}</span>
                <Icon className={`h-4 w-4 ${k.color}`} />
              </div>
              <p className="mt-2 text-2xl font-extrabold tabular-nums text-slate-900 dark:text-white">{k.val}</p>
            </div>
          );
        })}
      </div>

      {/* Tabs */}
      <div className="flex flex-wrap gap-2 border-b border-slate-200 pb-3 dark:border-slate-800">
        {(['overview', 'models', 'users', 'reports', 'audit'] as const).map((tab) => (
          <button
            key={tab}
            type="button"
            onClick={() => setActiveTab(tab)}
            className={`rounded-xl px-3.5 py-1.5 text-xs font-semibold capitalize transition ${
              activeTab === tab
                ? 'bg-blue-600 text-white'
                : 'bg-slate-100 text-slate-600 hover:bg-slate-200 dark:bg-navy-850 dark:text-slate-300 dark:hover:bg-navy-800'
            }`}
          >
            {tab}
          </button>
        ))}
      </div>

      {activeTab === 'overview' && (
        <div className="space-y-6">
          <div className="grid grid-cols-1 gap-5 lg:grid-cols-2">
            <div className="cs-card p-5">
              <h2 className="mb-4 text-sm font-bold text-slate-900 dark:text-white">{t.admin.dailyTrend}</h2>
              <div className="h-64 w-full">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={analytics?.daily_activity || []}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#334155" opacity={0.25} />
                    <XAxis dataKey="date" tick={{ fontSize: 10 }} tickFormatter={(d) => String(d).slice(5)} />
                    <YAxis allowDecimals={false} tick={{ fontSize: 11 }} />
                    <Tooltip />
                    <Legend wrapperStyle={{ fontSize: '12px' }} />
                    <Bar dataKey="HIGH" stackId="a" fill="#ef4444" name="High" />
                    <Bar dataKey="MEDIUM" stackId="a" fill="#f59e0b" name="Medium" />
                    <Bar dataKey="LOW" stackId="a" fill="#10b981" name="Low" />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </div>

            <div className="cs-card p-5">
              <h2 className="mb-4 text-sm font-bold text-slate-900 dark:text-white">{t.admin.categoryDist}</h2>
              <div className="h-64 w-full">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={analytics?.categories || []} layout="vertical" margin={{ left: 20 }}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#334155" opacity={0.25} />
                    <XAxis type="number" allowDecimals={false} tick={{ fontSize: 11 }} />
                    <YAxis type="category" dataKey="label" width={140} tick={{ fontSize: 10 }} />
                    <Tooltip />
                    <Bar dataKey="count" fill="#3b82f6" radius={[0, 6, 6, 0]} />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </div>
          </div>

          <div className="cs-card p-5">
            <h2 className="mb-3 text-sm font-bold text-slate-900 dark:text-white">{t.admin.recentDetections}</h2>
            <div className="overflow-x-auto">
              <table className="w-full text-left text-xs">
                <thead className="border-b border-slate-200 uppercase text-slate-500 dark:border-slate-800">
                  <tr>
                    <th className="py-2 pr-3">ID</th>
                    <th className="py-2 pr-3">Type</th>
                    <th className="py-2 pr-3">Risk</th>
                    <th className="py-2 pr-3">Category</th>
                    <th className="py-2 pr-3">Model</th>
                    <th className="py-2">Time</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100 dark:divide-slate-800/70">
                  {(summary?.recent_detections || []).map((d: any) => (
                    <tr key={d.id}>
                      <td className="py-2.5 pr-3 font-mono">#{d.id}</td>
                      <td className="py-2.5 pr-3 uppercase font-semibold">{d.scan_type}</td>
                      <td className="py-2.5 pr-3"><RiskBadge level={d.risk_level} /> ({d.risk_score})</td>
                      <td className="py-2.5 pr-3">{d.scam_category_label}</td>
                      <td className="py-2.5 pr-3 text-slate-500">{d.model_name}</td>
                      <td className="py-2.5 text-slate-500">{new Date(d.created_at).toLocaleString()}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </div>
      )}

      {activeTab === 'models' && (
        <div className="space-y-4">
          {(models?.models || []).map((m: any) => (
            <div key={m.id} className="cs-card p-5 space-y-3">
              <div className="flex flex-wrap items-center justify-between gap-2">
                <div className="flex items-center gap-2">
                  <Cpu className="h-5 w-5 text-cyan-500" />
                  <h3 className="text-base font-bold text-slate-900 dark:text-white">{m.name} (v{m.version})</h3>
                </div>
                <span
                  className={`rounded-full px-2.5 py-0.5 text-xs font-semibold ${
                    m.is_active
                      ? 'bg-emerald-500/15 text-emerald-700 dark:text-emerald-300'
                      : 'bg-slate-200 text-slate-600 dark:bg-navy-800 dark:text-slate-400'
                  }`}
                >
                  {m.is_active ? `Active • ${m.algorithm}` : `Archived Baseline • ${m.algorithm}`}
                </span>
              </div>
              <p className="text-xs text-slate-500">Dataset: {m.dataset_source} ({m.dataset_size?.toLocaleString()} samples)</p>
              <div className="grid grid-cols-2 gap-3 sm:grid-cols-6">
                {[
                  { k: 'Accuracy', v: `${(m.accuracy * 100).toFixed(2)}%` },
                  { k: 'Precision', v: `${(m.precision * 100).toFixed(2)}%` },
                  { k: 'Recall', v: `${(m.recall * 100).toFixed(2)}%` },
                  { k: 'F1-Score', v: `${(m.f1_score * 100).toFixed(2)}%` },
                  { k: 'FPR', v: `${(m.false_positive_rate * 100).toFixed(2)}%` },
                  { k: 'Latency', v: `${m.avg_inference_ms.toFixed(3)} ms` },
                ].map((stat) => (
                  <div key={stat.k} className="rounded-xl bg-slate-50 p-3 dark:bg-navy-950/70">
                    <p className="text-[10px] font-semibold uppercase text-slate-500">{stat.k}</p>
                    <p className="mt-1 text-base font-extrabold text-slate-900 dark:text-white">{stat.v}</p>
                  </div>
                ))}
              </div>
              {m.confusion_matrix && (
                <p className="font-mono text-xs text-slate-500">
                  Confusion Matrix — TN: {m.confusion_matrix.tn}, FP: {m.confusion_matrix.fp}, FN: {m.confusion_matrix.fn}, TP: {m.confusion_matrix.tp}
                </p>
              )}
            </div>
          ))}
        </div>
      )}

      {activeTab === 'users' && (
        <div className="cs-card overflow-x-auto p-5">
          <table className="w-full text-left text-xs">
            <thead className="border-b border-slate-200 uppercase text-slate-500 dark:border-slate-800">
              <tr>
                <th className="py-2 pr-3">Name</th>
                <th className="py-2 pr-3">Email</th>
                <th className="py-2 pr-3">Role</th>
                <th className="py-2 pr-3">Scans</th>
                <th className="py-2 pr-3">Status</th>
                <th className="py-2 text-right">Action</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100 dark:divide-slate-800/70">
              {users.map((u) => (
                <tr key={u.id}>
                  <td className="py-2.5 pr-3 font-semibold">{u.full_name}</td>
                  <td className="py-2.5 pr-3 text-slate-500">{u.email}</td>
                  <td className="py-2.5 pr-3 uppercase font-bold">{u.role}</td>
                  <td className="py-2.5 pr-3">{u.scan_count}</td>
                  <td className="py-2.5 pr-3">
                    <span className={`rounded-full px-2 py-0.5 text-[10px] font-bold ${u.is_active ? 'bg-emerald-500/15 text-emerald-600' : 'bg-red-500/15 text-red-500'}`}>
                      {u.is_active ? 'ACTIVE' : 'INACTIVE'}
                    </span>
                  </td>
                  <td className="py-2.5 text-right">
                    {u.role !== 'admin' && (
                      <button type="button" onClick={() => toggleUserStatus(u.id, u.is_active)} className="cs-btn-secondary py-1 px-2.5 text-[11px]">
                        {u.is_active ? t.admin.deactivate : t.admin.activate}
                      </button>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      {activeTab === 'reports' && (
        <div className="cs-card overflow-x-auto p-5">
          <table className="w-full text-left text-xs">
            <thead className="border-b border-slate-200 uppercase text-slate-500 dark:border-slate-800">
              <tr>
                <th className="py-2 pr-3">Reference</th>
                <th className="py-2 pr-3">Category</th>
                <th className="py-2 pr-3">Channel</th>
                <th className="py-2 pr-3">Loss</th>
                <th className="py-2 pr-3">Status</th>
                <th className="py-2">Created</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100 dark:divide-slate-800/70">
              {reports.map((r) => (
                <tr key={r.id}>
                  <td className="py-2.5 pr-3 font-mono font-semibold text-blue-500">{r.reference_code}</td>
                  <td className="py-2.5 pr-3">{r.category_label}</td>
                  <td className="py-2.5 pr-3">{r.channel}</td>
                  <td className="py-2.5 pr-3">{r.financial_loss_amount ? `${r.currency} ${r.financial_loss_amount}` : '—'}</td>
                  <td className="py-2.5 pr-3">
                    <select
                      aria-label={`Status for ${r.reference_code}`}
                      value={r.status}
                      onChange={(e) =>
                        void updateReportStatus(r.id, e.target.value as 'draft' | 'saved' | 'ready_to_file')
                      }
                      className="rounded-lg border border-slate-300 bg-white px-2 py-1 text-[11px] font-semibold uppercase dark:border-slate-700 dark:bg-navy-950"
                    >
                      <option value="draft">draft</option>
                      <option value="saved">saved</option>
                      <option value="ready_to_file">ready_to_file</option>
                    </select>
                  </td>
                  <td className="py-2.5 text-slate-500">{new Date(r.created_at).toLocaleDateString()}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      {activeTab === 'audit' && (
        <div className="cs-card overflow-x-auto p-5">
          {auditLogs.length === 0 ? (
            <p className="text-center text-xs text-slate-500">No administrative actions logged yet.</p>
          ) : (
            <table className="w-full text-left text-xs">
              <thead className="border-b border-slate-200 uppercase text-slate-500 dark:border-slate-800">
                <tr>
                  <th className="py-2 pr-3">Action</th>
                  <th className="py-2 pr-3">Target</th>
                  <th className="py-2 pr-3">Details</th>
                  <th className="py-2">Time</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100 dark:divide-slate-800/70">
                {auditLogs.map((l) => (
                  <tr key={l.id}>
                    <td className="py-2.5 pr-3 font-mono font-semibold">{l.action}</td>
                    <td className="py-2.5 pr-3">{l.target_type} #{l.target_id}</td>
                    <td className="py-2.5 pr-3 font-mono text-slate-500">{JSON.stringify(l.details)}</td>
                    <td className="py-2.5 text-slate-500">{new Date(l.created_at).toLocaleString()}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </div>
      )}
    </div>
  );
};
