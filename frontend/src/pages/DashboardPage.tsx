import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import {
  AlertTriangle,
  ArrowRight,
  BookOpen,
  FileText,
  Image as ImageIcon,
  Link2,
  MessageSquareWarning,
  QrCode,
  ShieldCheck,
  ShieldAlert,
} from 'lucide-react';
import api from '../services/api';
import type { DashboardData } from '../types';
import { useApp } from '../context/AppContext';
import { RiskBadge } from '../components/RiskBadge';
import { UnifiedScanner } from '../components/UnifiedScanner';
import { EmergencyCallBar } from '../components/EmergencyCallBar';
import { SpeakProblemCard } from '../components/SpeakProblemCard';

export const DashboardPage: React.FC = () => {
  const { language, t } = useApp();
  const [data, setData] = useState<DashboardData | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    let active = true;
    api
      .get<DashboardData>('/dashboard')
      .then((res) => {
        if (active) setData(res.data);
      })
      .finally(() => {
        if (active) setLoading(false);
      });
    return () => {
      active = false;
    };
  }, [language]);

  const statusText =
    data?.protection_status === 'Elevated Alert'
      ? t.dashboard.elevated
      : data?.protection_status === 'Active Monitoring'
      ? t.dashboard.monitoring
      : t.dashboard.protected;

  const quickActions = [
    {
      to: '/scan/sms',
      title: t.nav.smsScan,
      desc: t.dashboard.scanSmsDesc,
      icon: MessageSquareWarning,
      color: 'from-blue-600 to-indigo-600',
    },
    {
      to: '/scan/url',
      title: t.nav.urlScan,
      desc: t.dashboard.checkUrlDesc,
      icon: Link2,
      color: 'from-cyan-600 to-blue-600',
    },
    {
      to: '/scan/image',
      title: t.nav.imageScan,
      desc: t.dashboard.scanImageDesc,
      icon: ImageIcon,
      color: 'from-violet-600 to-purple-600',
    },
    {
      to: '/scan/qr',
      title: t.nav.qrScan,
      desc: t.dashboard.scanQrDesc,
      icon: QrCode,
      color: 'from-emerald-600 to-teal-600',
    },
  ];

  if (loading) {
    return (
      <div className="flex h-64 items-center justify-center">
        <div className="h-8 w-8 animate-spin rounded-full border-4 border-blue-500 border-t-transparent" />
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Greeting & Protection Status Banner (PDF p.5 top block) */}
      <div className="cs-card overflow-hidden bg-gradient-to-r from-navy-900 via-navy-850 to-blue-950 p-6 text-white dark:border-blue-500/20">
        <div className="flex flex-wrap items-center justify-between gap-4">
          <div className="space-y-1">
            <p className="text-xs font-semibold uppercase tracking-wider text-cyan-300">{t.appName}</p>
            <h1 className="text-2xl font-extrabold md:text-3xl">
              {t.dashboard.greeting}, {data?.greeting_name || 'User'} 👋
            </h1>
            <p className="text-sm text-slate-300">{t.common.disclaimerShort}</p>
          </div>
          <div className="flex items-center gap-2.5 rounded-2xl border border-emerald-400/30 bg-emerald-500/15 px-4 py-2.5">
            {data && data.high_risk_alerts >= 3 ? (
              <ShieldAlert className="h-6 w-6 text-amber-300" />
            ) : (
              <ShieldCheck className="h-6 w-6 text-emerald-300" />
            )}
            <div>
              <p className="text-[11px] uppercase tracking-wide text-slate-300">{t.dashboard.protectionStatus}</p>
              <p className="text-sm font-bold text-white">{statusText}</p>
            </div>
          </div>
        </div>
      </div>

      {/* ONE BIG CHECK BUTTON (Unified Smart Scanner) */}
      <UnifiedScanner />

      {/* Speak Your Problem (Telugu & English Voice Input) */}
      <SpeakProblemCard />

      {/* Prominent Emergency Contact Buttons (CALL 1930 + CALL FAMILY) */}
      <EmergencyCallBar showFamily />

      {/* 3 Real DB KPI Cards (PDF p.5: Messages checked | High-risk alerts | Reports drafted) */}
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-3">
        <div className="cs-card p-5">
          <div className="flex items-center justify-between">
            <span className="text-xs font-semibold uppercase tracking-wide text-slate-500 dark:text-slate-400">
              {t.dashboard.messagesChecked}
            </span>
            <ShieldCheck className="h-5 w-5 text-blue-500" />
          </div>
          <p className="mt-2 text-3xl font-extrabold tabular-nums text-slate-900 dark:text-white">
            {data?.total_scans ?? 0}
          </p>
        </div>

        <div className="cs-card p-5">
          <div className="flex items-center justify-between">
            <span className="text-xs font-semibold uppercase tracking-wide text-slate-500 dark:text-slate-400">
              {t.dashboard.highRiskAlerts}
            </span>
            <AlertTriangle className="h-5 w-5 text-red-500" />
          </div>
          <p className="mt-2 text-3xl font-extrabold tabular-nums text-red-600 dark:text-red-400">
            {data?.high_risk_alerts ?? 0}
          </p>
        </div>

        <div className="cs-card p-5">
          <div className="flex items-center justify-between">
            <span className="text-xs font-semibold uppercase tracking-wide text-slate-500 dark:text-slate-400">
              {t.dashboard.reportsDrafted}
            </span>
            <FileText className="h-5 w-5 text-amber-500" />
          </div>
          <p className="mt-2 text-3xl font-extrabold tabular-nums text-slate-900 dark:text-white">
            {data?.reports_drafted ?? 0}
          </p>
        </div>
      </div>

      {/* 4 Quick Actions (PDF p.5: Scan SMS | Check URL | Scan Image | Scan QR) */}
      <section className="space-y-3">
        <h2 className="text-base font-bold text-slate-900 dark:text-white">{t.dashboard.quickActions}</h2>
        <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
          {quickActions.map((act) => {
            const Icon = act.icon;
            return (
              <Link
                key={act.to}
                to={act.to}
                className="cs-card group flex flex-col justify-between p-5 transition hover:-translate-y-0.5 hover:border-blue-500/50 hover:shadow-md"
              >
                <div>
                  <div className={`mb-3 inline-flex h-14 w-14 items-center justify-center rounded-2xl bg-gradient-to-br ${act.color} text-white shadow-md`}>
                    <Icon className="h-7 w-7" strokeWidth={2.3} />
                  </div>
                  <h3 className="text-base font-extrabold text-slate-900 dark:text-white">{act.title}</h3>
                  <p className="mt-1 text-xs leading-relaxed text-slate-500 dark:text-slate-400">{act.desc}</p>
                </div>
                <span className="mt-3 inline-flex items-center gap-1 text-xs font-semibold text-blue-600 dark:text-blue-400">
                  Start <ArrowRight className="h-3.5 w-3.5 transition group-hover:translate-x-0.5" />
                </span>
              </Link>
            );
          })}
        </div>
      </section>

      {/* Recent Scan Results (PDF p.5: Item, risk level, reason, date) */}
      <section className="cs-card p-5">
        <div className="mb-4 flex items-center justify-between">
          <h2 className="text-base font-bold text-slate-900 dark:text-white">{t.dashboard.recentResults}</h2>
          <Link to="/history" className="text-xs font-semibold text-blue-600 hover:underline dark:text-blue-400">
            {t.dashboard.viewAll}
          </Link>
        </div>

        {!data || data.recent_scans.length === 0 ? (
          <div className="rounded-xl border border-dashed border-slate-300 p-8 text-center text-sm text-slate-500 dark:border-slate-700 dark:text-slate-400">
            {t.dashboard.noScansYet}
          </div>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-left text-sm">
              <thead>
                <tr className="border-b border-slate-200 text-xs uppercase text-slate-500 dark:border-slate-800 dark:text-slate-400">
                  <th className="py-2.5 pr-4">{t.dashboard.item}</th>
                  <th className="py-2.5 pr-4">{t.dashboard.riskLevel}</th>
                  <th className="py-2.5 pr-4">{t.dashboard.reason}</th>
                  <th className="py-2.5">{t.dashboard.date}</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100 dark:divide-slate-800/70">
                {data.recent_scans.map((scan) => (
                  <tr key={scan.id} className="hover:bg-slate-50 dark:hover:bg-navy-850/50">
                    <td className="max-w-[220px] py-3 pr-4">
                      <span className="mr-1.5 rounded bg-slate-100 px-1.5 py-0.5 text-[10px] font-bold uppercase text-slate-600 dark:bg-navy-800 dark:text-slate-300">
                        {scan.scan_type}
                      </span>
                      <span className="truncate font-medium text-slate-800 dark:text-slate-200">
                        {scan.input_summary.slice(0, 60)}
                      </span>
                    </td>
                    <td className="py-3 pr-4">
                      <RiskBadge level={scan.risk_level} />
                      <span className="ml-2 font-mono text-xs text-slate-500">{scan.risk_score}</span>
                    </td>
                    <td className="max-w-[280px] truncate py-3 pr-4 text-xs text-slate-600 dark:text-slate-400">
                      {scan.scam_category_label}
                    </td>
                    <td className="whitespace-nowrap py-3 text-xs text-slate-500 dark:text-slate-400">
                      {new Date(scan.created_at).toLocaleDateString()}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </section>

      {/* Safety Tips & Scam-Type Guides (PDF p.5 bottom section) */}
      <section className="space-y-3">
        <div className="flex items-center justify-between">
          <h2 className="text-base font-bold text-slate-900 dark:text-white">{t.dashboard.safetyTips}</h2>
          <Link to="/guides" className="inline-flex items-center gap-1 text-xs font-semibold text-blue-600 hover:underline dark:text-blue-400">
            <BookOpen className="h-3.5 w-3.5" />
            {t.common.openGuide}
          </Link>
        </div>
        <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
          {(data?.safety_tips || []).map((tip, idx) => (
            <div key={idx} className="cs-card p-4">
              <h3 className="text-sm font-bold text-blue-600 dark:text-cyan-400">
                {language === 'te' ? tip.title_te : tip.title_en}
              </h3>
              <p className="mt-1 text-xs leading-relaxed text-slate-600 dark:text-slate-300">
                {language === 'te' ? tip.body_te : tip.body_en}
              </p>
            </div>
          ))}
        </div>
      </section>
    </div>
  );
};
