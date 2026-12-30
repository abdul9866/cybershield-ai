import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import {
  Bell,
  CheckCircle2,
  ExternalLink,
  Globe,
  HelpCircle,
  Lock,
  LogOut,
  Moon,
  PhoneCall,
  Settings,
  Sun,
  Trash2,
  User as UserIcon,
  Users,
} from 'lucide-react';
import api, { getApiErrorMessage } from '../services/api';
import { useApp } from '../context/AppContext';
import type { Language, TrustedContact, UserSettings } from '../types';

export const SettingsPage: React.FC = () => {
  const { user, settings, language, theme, setLanguage, setTheme, refreshUser, logout, updateSettingsState, t } = useApp();
  const navigate = useNavigate();

  const [fullName, setFullName] = useState(user?.full_name || '');
  const [phone, setPhone] = useState(user?.phone || '');
  const [localMsg, setLocalMsg] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  // Trusted contacts
  const [contacts, setContacts] = useState<TrustedContact[]>([]);
  const [cName, setCName] = useState('');
  const [cRel, setCRel] = useState('Family');
  const [cEmail, setCEmail] = useState('');
  const [cPhone, setCPhone] = useState('');
  const [cConsent, setCConsent] = useState(false);

  const loadContacts = async () => {
    try {
      const { data } = await api.get<TrustedContact[]>('/family/contacts');
      setContacts(data);
    } catch {
      // ignore
    }
  };

  useEffect(() => {
    setFullName(user?.full_name || '');
    setPhone(user?.phone || '');
    void loadContacts();
  }, [user]);

  const showNotice = (msg: string) => {
    setError(null);
    setLocalMsg(msg);
    setTimeout(() => setLocalMsg(null), 4000);
  };

  const handleSaveProfile = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      await api.put('/auth/profile', {
        full_name: fullName.trim(),
        phone: phone.trim() || undefined,
      });
      await refreshUser();
      showNotice(t.common.saved);
    } catch (err) {
      setError(getApiErrorMessage(err));
    }
  };

  const patchSetting = async (patch: Partial<UserSettings>) => {
    try {
      const { data } = await api.put<UserSettings>('/settings', patch);
      updateSettingsState(data);
      showNotice(t.common.saved);
    } catch (err) {
      setError(getApiErrorMessage(err));
    }
  };

  const handleAddContact = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    try {
      await api.post('/family/contacts', {
        name: cName.trim(),
        relationship_label: cRel.trim(),
        email: cEmail.trim() || undefined,
        phone: cPhone.trim() || undefined,
        consent_given: cConsent,
      });
      setCName('');
      setCEmail('');
      setCPhone('');
      setCConsent(false);
      await loadContacts();
      showNotice('Trusted contact added.');
    } catch (err) {
      setError(getApiErrorMessage(err));
    }
  };

  const handleDeleteContact = async (id: number) => {
    await api.delete(`/family/contacts/${id}`);
    await loadContacts();
  };

  const handleClearHistory = async () => {
    if (!window.confirm(t.history.confirmClear)) return;
    await api.delete('/history');
    showNotice('Scan history permanently deleted.');
  };

  const handleDeleteAccount = async () => {
    if (!window.confirm(t.settings.deleteAccountWarn)) return;
    await api.delete('/auth/account');
    await logout();
    navigate('/login');
  };

  const Toggle: React.FC<{ checked: boolean; onChange: (val: boolean) => void }> = ({ checked, onChange }) => (
    <button
      type="button"
      role="switch"
      aria-checked={checked}
      onClick={() => onChange(!checked)}
      className={`relative inline-flex h-6 w-11 shrink-0 items-center rounded-full transition ${
        checked ? 'bg-blue-600' : 'bg-slate-300 dark:bg-slate-700'
      }`}
    >
      <span
        className={`inline-block h-4 w-4 transform rounded-full bg-white transition ${
          checked ? 'translate-x-6' : 'translate-x-1'
        }`}
      />
    </button>
  );

  return (
    <div className="space-y-5">
      <div className="space-y-1">
        <div className="flex items-center gap-2.5">
          <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-blue-600/15 text-blue-600 dark:text-blue-400">
            <Settings className="h-5 w-5" />
          </div>
          <h1 className="text-2xl font-extrabold text-slate-900 dark:text-white">{t.settings.title}</h1>
        </div>
        <p className="text-sm text-slate-600 dark:text-slate-400">{t.settings.subtitle}</p>
      </div>

      {localMsg && (
        <div className="flex items-center gap-2 rounded-xl bg-emerald-500/10 p-3 text-xs font-semibold text-emerald-700 dark:text-emerald-300">
          <CheckCircle2 className="h-4 w-4" /> {localMsg}
        </div>
      )}
      {error && (
        <div className="rounded-xl bg-red-500/10 p-3 text-xs font-semibold text-red-600 dark:text-red-400">{error}</div>
      )}

      {/* 1. Profile (PDF p.6 top block) */}
      <form onSubmit={handleSaveProfile} className="cs-card space-y-4 p-5">
        <h2 className="flex items-center gap-2 text-sm font-bold text-slate-900 dark:text-white">
          <UserIcon className="h-4 w-4 text-blue-500" /> {t.settings.profile}
        </h2>
        <div className="grid grid-cols-1 gap-4 md:grid-cols-3">
          <div>
            <label className="mb-1 block text-xs font-semibold text-slate-600 dark:text-slate-400">{t.auth.fullName}</label>
            <input type="text" value={fullName} onChange={(e) => setFullName(e.target.value)} className="cs-input" required />
          </div>
          <div>
            <label className="mb-1 block text-xs font-semibold text-slate-600 dark:text-slate-400">{t.auth.email}</label>
            <input type="email" value={user?.email || ''} disabled className="cs-input opacity-70" />
          </div>
          <div>
            <label className="mb-1 block text-xs font-semibold text-slate-600 dark:text-slate-400">{t.auth.phone}</label>
            <input type="tel" value={phone} onChange={(e) => setPhone(e.target.value)} className="cs-input" placeholder="+91 98XXXXXXXX" />
          </div>
        </div>
        <button type="submit" className="cs-btn-primary text-xs">{t.common.save}</button>
      </form>

      {/* 2. Language (PDF p.6) */}
      <div className="cs-card flex flex-wrap items-center justify-between gap-4 p-5">
        <div>
          <h2 className="flex items-center gap-2 text-sm font-bold text-slate-900 dark:text-white">
            <Globe className="h-4 w-4 text-blue-500" /> {t.settings.language}
          </h2>
          <p className="text-xs text-slate-500">Telugu / English</p>
        </div>
        <div className="flex gap-2">
          {(['en', 'te'] as Language[]).map((lng) => (
            <button
              key={lng}
              type="button"
              onClick={() => void setLanguage(lng)}
              className={`rounded-xl px-4 py-2 text-xs font-semibold transition ${
                language === lng ? 'bg-blue-600 text-white' : 'border border-slate-300 dark:border-slate-700'
              }`}
            >
              {lng === 'en' ? 'English' : 'తెలుగు'}
            </button>
          ))}
        </div>
      </div>

      {/* 3. SMS scanning preference (PDF p.6 + honest browser disclaimer!) */}
      <div className="cs-card space-y-2 p-5">
        <div className="flex items-center justify-between gap-4">
          <div>
            <h2 className="text-sm font-bold text-slate-900 dark:text-white">{t.settings.smsPermission}</h2>
            <p className="text-xs text-slate-500">{settings?.sms_disclaimer || t.settings.smsNote}</p>
          </div>
          <Toggle
            checked={settings?.sms_scanning_enabled ?? true}
            onChange={(v) => void patchSetting({ sms_scanning_enabled: v })}
          />
        </div>
      </div>

      {/* 4. Notifications (PDF p.6) */}
      <div className="cs-card space-y-4 p-5">
        <h2 className="flex items-center gap-2 text-sm font-bold text-slate-900 dark:text-white">
          <Bell className="h-4 w-4 text-blue-500" /> {t.settings.notifications}
        </h2>
        <div className="flex items-center justify-between">
          <span className="text-sm text-slate-700 dark:text-slate-300">{t.settings.highRiskAlerts}</span>
          <Toggle
            checked={settings?.high_risk_alerts ?? true}
            onChange={(v) => void patchSetting({ high_risk_alerts: v })}
          />
        </div>
        <div className="flex items-center justify-between">
          <span className="text-sm text-slate-700 dark:text-slate-300">{t.settings.weeklySummary}</span>
          <Toggle
            checked={settings?.weekly_summary ?? false}
            onChange={(v) => void patchSetting({ weekly_summary: v })}
          />
        </div>
      </div>

      {/* 5. Family Alert & Trusted Contact (PDF p.6) */}
      <div className="cs-card space-y-4 p-5">
        <div className="flex items-center justify-between gap-4">
          <div>
            <h2 className="flex items-center gap-2 text-sm font-bold text-slate-900 dark:text-white">
              <Users className="h-4 w-4 text-blue-500" /> {t.settings.familyAlert}
            </h2>
            <p className="text-xs text-slate-500">{t.settings.providerNote}</p>
          </div>
          <Toggle
            checked={settings?.family_alert_enabled ?? false}
            onChange={(v) => void patchSetting({ family_alert_enabled: v })}
          />
        </div>

        {contacts.length > 0 && (
          <div className="space-y-2">
            {contacts.map((c) => (
              <div key={c.id} className="flex items-center justify-between rounded-xl border border-slate-200 px-3.5 py-2.5 text-xs dark:border-slate-800">
                <div>
                  <span className="font-bold text-slate-900 dark:text-white">{c.name}</span>
                  <span className="ml-2 text-slate-500">({c.relationship_label})</span>
                  <p className="text-slate-500">{c.email || ''} {c.phone ? `• ${c.phone}` : ''}</p>
                </div>
                <button type="button" onClick={() => handleDeleteContact(c.id)} className="text-red-500 hover:underline">
                  <Trash2 className="h-4 w-4" />
                </button>
              </div>
            ))}
          </div>
        )}

        <form onSubmit={handleAddContact} className="space-y-3 rounded-xl bg-slate-50 p-4 dark:bg-navy-950/60">
          <h3 className="text-xs font-bold uppercase text-slate-500">{t.settings.addContact}</h3>
          <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">
            <input type="text" required value={cName} onChange={(e) => setCName(e.target.value)} className="cs-input" placeholder={t.settings.contactName} />
            <input type="text" value={cRel} onChange={(e) => setCRel(e.target.value)} className="cs-input" placeholder={t.settings.relationship} />
            <input type="email" value={cEmail} onChange={(e) => setCEmail(e.target.value)} className="cs-input" placeholder="Email (recommended)" />
            <input type="tel" value={cPhone} onChange={(e) => setCPhone(e.target.value)} className="cs-input" placeholder="Phone number" />
          </div>
          <label className="flex items-start gap-2 text-xs text-slate-600 dark:text-slate-300">
            <input type="checkbox" required checked={cConsent} onChange={(e) => setCConsent(e.target.checked)} className="mt-0.5 rounded" />
            <span>{t.settings.consentLabel}</span>
          </label>
          <button type="submit" className="cs-btn-secondary text-xs">{t.settings.addContact}</button>
        </form>
      </div>

      {/* 6. Privacy (PDF p.6) */}
      <div className="cs-card space-y-4 p-5">
        <h2 className="flex items-center gap-2 text-sm font-bold text-slate-900 dark:text-white">
          <Lock className="h-4 w-4 text-blue-500" /> {t.settings.privacy}
        </h2>
        <div className="flex items-center justify-between">
          <span className="text-sm text-slate-700 dark:text-slate-300">{t.settings.dataRetention}</span>
          <Toggle
            checked={settings?.data_retention_enabled ?? true}
            onChange={(v) => void patchSetting({ data_retention_enabled: v })}
          />
        </div>
        <button type="button" onClick={handleClearHistory} className="cs-btn-secondary text-xs text-red-600 dark:text-red-400">
          <Trash2 className="h-3.5 w-3.5" /> {t.settings.deleteHistory}
        </button>
      </div>

      {/* 7. Appearance & Help side-by-side (PDF p.6!) */}
      <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
        <div className="cs-card space-y-3 p-5">
          <h2 className="text-sm font-bold text-slate-900 dark:text-white">{t.settings.appearance}</h2>
          <div className="flex gap-2">
            <button
              type="button"
              onClick={() => void setTheme('light')}
              className={`inline-flex items-center gap-2 rounded-xl px-4 py-2 text-xs font-semibold ${
                theme === 'light' ? 'bg-blue-600 text-white' : 'border border-slate-300 dark:border-slate-700'
              }`}
            >
              <Sun className="h-4 w-4" /> {t.settings.lightMode}
            </button>
            <button
              type="button"
              onClick={() => void setTheme('dark')}
              className={`inline-flex items-center gap-2 rounded-xl px-4 py-2 text-xs font-semibold ${
                theme === 'dark' ? 'bg-blue-600 text-white' : 'border border-slate-300 dark:border-slate-700'
              }`}
            >
              <Moon className="h-4 w-4" /> {t.settings.darkMode}
            </button>
          </div>
        </div>

        <div className="cs-card space-y-2 p-5">
          <h2 className="flex items-center gap-2 text-sm font-bold text-slate-900 dark:text-white">
            <HelpCircle className="h-4 w-4 text-blue-500" /> {t.settings.help}
          </h2>
          <p className="flex items-center gap-2 text-sm font-bold text-red-600 dark:text-red-400">
            <PhoneCall className="h-4 w-4" /> Helpline: 1930
          </p>
          <a
            href="https://cybercrime.gov.in/"
            target="_blank"
            rel="noopener noreferrer"
            className="inline-flex items-center gap-1 text-xs font-semibold text-blue-600 hover:underline dark:text-blue-400"
          >
            https://cybercrime.gov.in/ <ExternalLink className="h-3.5 w-3.5" />
          </a>
        </div>
      </div>

      {/* 8. Logout & Delete Account side-by-side (PDF p.6 bottom!) */}
      <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
        <button
          type="button"
          onClick={async () => {
            await logout();
            navigate('/login');
          }}
          className="cs-card flex items-center justify-center gap-2 p-4 text-sm font-bold text-slate-700 transition hover:bg-slate-100 dark:text-slate-200 dark:hover:bg-navy-800"
        >
          <LogOut className="h-4 w-4" /> {t.nav.logout}
        </button>

        <button
          type="button"
          onClick={handleDeleteAccount}
          className="cs-card flex items-center justify-center gap-2 border-red-500/40 p-4 text-sm font-bold text-red-600 transition hover:bg-red-500/10 dark:text-red-400"
        >
          <Trash2 className="h-4 w-4" /> {t.settings.deleteAccount}
        </button>
      </div>
    </div>
  );
};
