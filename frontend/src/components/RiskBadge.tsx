import React from 'react';
import { AlertTriangle, CheckCircle2, HelpCircle, ShieldAlert } from 'lucide-react';
import type { RiskLevel } from '../types';
import { useApp } from '../context/AppContext';

export const RiskBadge: React.FC<{ level: RiskLevel; isUncertain?: boolean; size?: 'sm' | 'md' }> = ({
  level,
  isUncertain = false,
  size = 'sm',
}) => {
  const { t } = useApp();
  const base = size === 'sm' ? 'px-2.5 py-0.5 text-xs' : 'px-3.5 py-1 text-sm';

  if (isUncertain && level !== 'HIGH') {
    return (
      <span className={`inline-flex items-center gap-1 rounded-full border border-sky-500/30 bg-sky-500/10 font-semibold text-sky-600 dark:text-sky-300 ${base}`}>
        <HelpCircle className="h-3.5 w-3.5" />
        {t.common.uncertain}
      </span>
    );
  }

  if (level === 'HIGH') {
    return (
      <span className={`inline-flex items-center gap-1 rounded-full border border-red-500/30 bg-red-500/10 font-semibold text-red-600 dark:text-red-400 ${base}`}>
        <ShieldAlert className="h-3.5 w-3.5" />
        {t.common.high}
      </span>
    );
  }

  if (level === 'MEDIUM') {
    return (
      <span className={`inline-flex items-center gap-1 rounded-full border border-amber-500/30 bg-amber-500/10 font-semibold text-amber-700 dark:text-amber-300 ${base}`}>
        <AlertTriangle className="h-3.5 w-3.5" />
        {t.common.medium}
      </span>
    );
  }

  return (
    <span className={`inline-flex items-center gap-1 rounded-full border border-emerald-500/30 bg-emerald-500/10 font-semibold text-emerald-700 dark:text-emerald-400 ${base}`}>
      <CheckCircle2 className="h-3.5 w-3.5" />
      {t.common.low}
    </span>
  );
};

export const RiskScoreGauge: React.FC<{ score: number; level: RiskLevel }> = ({ score, level }) => {
  const colorClass =
    level === 'HIGH'
      ? 'bg-red-500 text-red-600 dark:text-red-400'
      : level === 'MEDIUM'
      ? 'bg-amber-500 text-amber-600 dark:text-amber-400'
      : 'bg-emerald-500 text-emerald-600 dark:text-emerald-400';

  const barBg =
    level === 'HIGH' ? 'bg-red-500' : level === 'MEDIUM' ? 'bg-amber-500' : 'bg-emerald-500';

  return (
    <div className="space-y-1.5">
      <div className="flex items-baseline justify-between">
        <span className={`text-3xl font-extrabold tabular-nums ${colorClass.split(' ').slice(1).join(' ')}`}>
          {score}
          <span className="text-base font-medium text-slate-500 dark:text-slate-400">/100</span>
        </span>
      </div>
      <div className="h-2.5 w-full overflow-hidden rounded-full bg-slate-200 dark:bg-slate-800">
        <div
          className={`h-full rounded-full transition-all duration-500 ${barBg}`}
          style={{ width: `${Math.max(4, Math.min(100, score))}%` }}
        />
      </div>
    </div>
  );
};
