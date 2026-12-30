import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { Phone, Users } from 'lucide-react';
import api from '../services/api';
import { useApp } from '../context/AppContext';
import type { TrustedContact } from '../types';

interface Props {
  showFamily?: boolean;
  compact?: boolean;
}

/**
 * Two prominent, accessible emergency buttons:
 * A. CALL 1930 — direct tel:1930 link (no registration/form required!)
 * B. CALL FAMILY — direct tel: link to user's saved trusted contact (never auto-calls).
 */
export const EmergencyCallBar: React.FC<Props> = ({ showFamily = true, compact = false }) => {
  const { user, language } = useApp();
  const [familyContact, setFamilyContact] = useState<TrustedContact | null>(null);
  const [loaded, setLoaded] = useState(false);

  useEffect(() => {
    if (!showFamily || !user) {
      setLoaded(true);
      return;
    }
    let active = true;
    api
      .get<TrustedContact[]>('/family/contacts')
      .then((res) => {
        if (!active) return;
        const withPhone = (res.data || []).find((c) => c.is_active && c.phone && c.phone.trim().length >= 5);
        setFamilyContact(withPhone || null);
      })
      .catch(() => {
        if (active) setFamilyContact(null);
      })
      .finally(() => {
        if (active) setLoaded(true);
      });
    return () => {
      active = false;
    };
  }, [showFamily, user]);

  const cleanTel = (raw: string) => raw.replace(/[^\d+]/g, '');
  const padClass = compact ? 'px-4 py-2.5 text-sm' : 'px-5 py-4 text-base';

  return (
    <div className="space-y-2">
      <div className={`grid grid-cols-1 gap-3 ${showFamily ? 'sm:grid-cols-2' : ''}`}>
        {/* A. CALL 1930 — Always direct, zero form required */}
        <a
          href="tel:1930"
          className={`flex items-center justify-center gap-3 rounded-2xl bg-red-600 font-extrabold text-white shadow-md transition hover:bg-red-700 active:scale-[0.99] ${padClass}`}
        >
          <Phone className="h-6 w-6 shrink-0" strokeWidth={2.25} />
          <span>{language === 'te' ? '1930 కి కాల్ చేయండి' : 'CALL 1930'}</span>
        </a>

        {/* B. CALL FAMILY — Direct tel: link if configured, else clear setup notice */}
        {showFamily &&
          (familyContact && familyContact.phone ? (
            <a
              href={`tel:${cleanTel(familyContact.phone)}`}
              className={`flex items-center justify-center gap-3 rounded-2xl bg-blue-600 font-extrabold text-white shadow-md transition hover:bg-blue-700 active:scale-[0.99] ${padClass}`}
            >
              <Users className="h-6 w-6 shrink-0" strokeWidth={2.25} />
              <span className="truncate">
                {language === 'te'
                  ? `కుటుంబానికి కాల్ (${familyContact.name})`
                  : `CALL FAMILY (${familyContact.name})`}
              </span>
            </a>
          ) : (
            <Link
              to="/settings"
              className={`flex items-center justify-center gap-3 rounded-2xl border-2 border-dashed border-blue-400 bg-blue-50 font-bold text-blue-800 transition hover:bg-blue-100 dark:border-blue-500/50 dark:bg-blue-950/40 dark:text-blue-200 ${padClass}`}
            >
              <Users className="h-6 w-6 shrink-0" strokeWidth={2.25} />
              <span>
                {language === 'te'
                  ? 'కుటుంబ నంబర్ జోడించండి'
                  : 'Set Up Family Contact'}
              </span>
            </Link>
          ))}
      </div>

      {showFamily && loaded && !familyContact && (
        <p className="text-center text-xs text-slate-600 dark:text-slate-400">
          {language === 'te'
            ? 'కుటుంబ సభ్యులకు నేరుగా కాల్ చేయడానికి సెట్టింగ్‌లలో వారి ఫోన్ నంబర్‌ను జోడించండి.'
            : 'Add a trusted family phone number in Settings to enable one-tap CALL FAMILY.'}
        </p>
      )}
    </div>
  );
};
