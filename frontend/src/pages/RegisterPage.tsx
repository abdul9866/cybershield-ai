import React, { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { AlertCircle, Shield } from 'lucide-react';
import api, { getApiErrorMessage } from '../services/api';
import { useApp } from '../context/AppContext';
import type { Language } from '../types';

export const RegisterPage: React.FC = () => {
  const { login, language, setLanguage, t } = useApp();
  const navigate = useNavigate();

  const [fullName, setFullName] = useState('');
  const [email, setEmail] = useState('');
  const [phone, setPhone] = useState('');
  const [password, setPassword] = useState('');
  const [confirmPassword, setConfirmPassword] = useState('');
  const [prefLang, setPrefLang] = useState<Language>(language);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    if (password.length < 8) {
      setError('Password must be at least 8 characters long.');
      return;
    }
    if (password !== confirmPassword) {
      setError('Passwords do not match.');
      return;
    }
    setLoading(true);
    try {
      const { data } = await api.post('/auth/register', {
        full_name: fullName.trim(),
        email: email.trim(),
        password,
        phone: phone.trim() || undefined,
        preferred_language: prefLang,
      });
      await login(data.access_token, data.user);
      await setLanguage(prefLang);
      navigate('/dashboard');
    } catch (err) {
      setError(getApiErrorMessage(err));
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-100 via-white to-blue-50 dark:from-navy-950 dark:via-navy-900 dark:to-slate-950 flex items-center justify-center px-4 py-10">
      <div className="w-full max-w-md space-y-6">
        <div className="text-center space-y-2">
          <div className="mx-auto flex h-12 w-12 items-center justify-center rounded-2xl bg-gradient-to-br from-blue-600 to-cyan-500 text-white shadow-xl shadow-blue-500/25">
            <Shield className="h-7 w-7" />
          </div>
          <h1 className="text-2xl font-extrabold text-slate-900 dark:text-white">{t.auth.createAccount}</h1>
          <p className="text-xs text-slate-500 dark:text-slate-400">{t.auth.registerSubtitle}</p>
        </div>

        <div className="cs-card p-6 md:p-7">
          {error && (
            <div className="mb-4 flex items-center gap-2 rounded-xl border border-red-500/30 bg-red-500/10 p-3 text-xs font-medium text-red-600 dark:text-red-400">
              <AlertCircle className="h-4 w-4 shrink-0" />
              {error}
            </div>
          )}

          <form onSubmit={handleSubmit} className="space-y-4">
            <div>
              <label className="mb-1 block text-xs font-semibold text-slate-700 dark:text-slate-300">
                {t.auth.fullName}
              </label>
              <input type="text" required value={fullName} onChange={(e) => setFullName(e.target.value)} className="cs-input" placeholder="Vadlamudi Tejaswini" />
            </div>

            <div>
              <label className="mb-1 block text-xs font-semibold text-slate-700 dark:text-slate-300">
                {t.auth.email}
              </label>
              <input type="email" required value={email} onChange={(e) => setEmail(e.target.value)} className="cs-input" placeholder="you@example.com" />
            </div>

            <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">
              <div>
                <label className="mb-1 block text-xs font-semibold text-slate-700 dark:text-slate-300">
                  {t.auth.phone}
                </label>
                <input type="tel" value={phone} onChange={(e) => setPhone(e.target.value)} className="cs-input" placeholder="+91 98XXXXXXXX" />
              </div>
              <div>
                <label className="mb-1 block text-xs font-semibold text-slate-700 dark:text-slate-300">
                  {t.auth.languagePref}
                </label>
                <select value={prefLang} onChange={(e) => setPrefLang(e.target.value as Language)} className="cs-input">
                  <option value="en">English</option>
                  <option value="te">తెలుగు (Telugu)</option>
                </select>
              </div>
            </div>

            <div>
              <label className="mb-1 block text-xs font-semibold text-slate-700 dark:text-slate-300">
                {t.auth.password}
              </label>
              <input type="password" required minLength={8} value={password} onChange={(e) => setPassword(e.target.value)} className="cs-input" placeholder="Min. 8 characters" />
            </div>

            <div>
              <label className="mb-1 block text-xs font-semibold text-slate-700 dark:text-slate-300">
                {t.auth.confirmPassword}
              </label>
              <input type="password" required value={confirmPassword} onChange={(e) => setConfirmPassword(e.target.value)} className="cs-input" placeholder="Re-enter password" />
            </div>

            <button type="submit" disabled={loading} className="cs-btn-primary w-full py-2.5">
              {loading ? t.common.loading : t.auth.registerBtn}
            </button>
          </form>

          <p className="mt-5 text-center text-xs text-slate-600 dark:text-slate-400">
            {t.auth.haveAccount}{' '}
            <Link to="/login" className="font-semibold text-blue-600 hover:underline dark:text-blue-400">
              {t.nav.login}
            </Link>
          </p>
        </div>
      </div>
    </div>
  );
};
