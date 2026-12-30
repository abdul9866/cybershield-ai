import React, { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { AlertCircle, Phone, Shield } from 'lucide-react';
import api, { getApiErrorMessage } from '../services/api';
import { useApp } from '../context/AppContext';
import { LanguageSwitch } from '../components/LanguageSwitch';

export const RegisterPage: React.FC = () => {
  const { login, language, t } = useApp();
  const navigate = useNavigate();

  const [fullName, setFullName] = useState('');
  const [email, setEmail] = useState('');
  const [phone, setPhone] = useState('');
  const [password, setPassword] = useState('');
  const [confirmPassword, setConfirmPassword] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    if (password.length < 8) {
      setError(
        language === 'te'
          ? 'పాస్‌వర్డ్ కనీసం 8 అక్షరాలు ఉండాలి.'
          : 'Password must be at least 8 characters long.'
      );
      return;
    }
    if (password !== confirmPassword) {
      setError(language === 'te' ? 'పాస్‌వర్డ్‌లు సరిపోలలేదు.' : 'Passwords do not match.');
      return;
    }
    setLoading(true);
    try {
      const { data } = await api.post('/auth/register', {
        full_name: fullName.trim(),
        email: email.trim(),
        password,
        phone: phone.trim() || undefined,
        preferred_language: language,
      });
      await login(data.access_token, data.user);
      navigate('/dashboard');
    } catch (err) {
      setError(getApiErrorMessage(err));
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-b from-sky-50 via-white to-blue-100/70 dark:from-navy-950 dark:via-navy-900 dark:to-slate-950 flex flex-col">
      <header className="flex flex-wrap items-center justify-between gap-3 px-5 py-4 md:px-8">
        <div className="flex items-center gap-2.5">
          <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-blue-600 text-white shadow-md">
            <Shield className="h-6 w-6" strokeWidth={2.25} />
          </div>
          <span className="text-xl font-extrabold tracking-tight text-blue-700 dark:text-white">
            {t.appName}
          </span>
        </div>
        <LanguageSwitch />
      </header>

      <div className="flex flex-1 flex-col items-center justify-center px-4 pb-10">
        <div className="w-full max-w-md space-y-5">
          <div className="rounded-3xl border border-blue-100 bg-white p-7 shadow-xl shadow-blue-900/5 md:p-8 dark:border-slate-800 dark:bg-navy-900">
            <div className="mb-5 text-center">
              <h1 className="text-2xl font-extrabold text-slate-900 dark:text-white">
                {t.auth.createAccount}
              </h1>
              <p className="mt-1 text-sm text-slate-500 dark:text-slate-400">{t.auth.registerSubtitle}</p>
            </div>

            {error && (
              <div className="mb-4 flex items-center gap-2 rounded-xl border border-red-200 bg-red-50 p-3 text-sm font-medium text-red-700 dark:border-red-800 dark:bg-red-950/40 dark:text-red-300">
                <AlertCircle className="h-5 w-5 shrink-0" />
                {error}
              </div>
            )}

            <form onSubmit={handleSubmit} className="space-y-4">
              <div>
                <label className="mb-1 block text-sm font-bold text-slate-800 dark:text-slate-200">
                  {t.auth.fullName}
                </label>
                <input type="text" required value={fullName} onChange={(e) => setFullName(e.target.value)} className="cs-input py-3 text-base" />
              </div>

              <div>
                <label className="mb-1 block text-sm font-bold text-slate-800 dark:text-slate-200">
                  {t.auth.email}
                </label>
                <input type="email" required value={email} onChange={(e) => setEmail(e.target.value)} className="cs-input py-3 text-base" placeholder="you@example.com" />
              </div>

              <div>
                <label className="mb-1 block text-sm font-bold text-slate-800 dark:text-slate-200">
                  {t.auth.phone}
                </label>
                <input type="tel" value={phone} onChange={(e) => setPhone(e.target.value)} className="cs-input py-3 text-base" placeholder="+91 98XXXXXXXX" />
              </div>

              <div>
                <label className="mb-1 block text-sm font-bold text-slate-800 dark:text-slate-200">
                  {t.auth.password}
                </label>
                <input type="password" required minLength={8} value={password} onChange={(e) => setPassword(e.target.value)} className="cs-input py-3 text-base" />
              </div>

              <div>
                <label className="mb-1 block text-sm font-bold text-slate-800 dark:text-slate-200">
                  {t.auth.confirmPassword}
                </label>
                <input type="password" required value={confirmPassword} onChange={(e) => setConfirmPassword(e.target.value)} className="cs-input py-3 text-base" />
              </div>

              <button type="submit" disabled={loading} className="w-full rounded-2xl bg-blue-600 py-3.5 text-base font-extrabold text-white shadow-md transition hover:bg-blue-700 disabled:opacity-60">
                {loading ? t.common.loading : t.auth.registerBtn}
              </button>
            </form>

            <p className="mt-5 text-center text-sm text-slate-600 dark:text-slate-400">
              {t.auth.haveAccount}{' '}
              <Link to="/login" className="font-bold text-blue-600 hover:underline dark:text-blue-400">
                {t.nav.login}
              </Link>
            </p>
          </div>

          <a
            href="tel:1930"
            className="flex w-full items-center justify-center gap-2.5 rounded-2xl bg-red-600 px-5 py-3.5 text-base font-extrabold text-white shadow-md transition hover:bg-red-700"
          >
            <Phone className="h-5 w-5" strokeWidth={2.4} />
            <span>{language === 'te' ? 'సైబర్ మోసం? 1930 కి కాల్ చేయండి' : 'Emergency? CALL 1930'}</span>
          </a>
        </div>
      </div>
    </div>
  );
};
