import React, { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { AlertCircle, CheckCircle2, Eye, EyeOff, Lock, Mail, Moon, Phone, Shield, Sun } from 'lucide-react';
import api, { getApiErrorMessage } from '../services/api';
import { useApp } from '../context/AppContext';
import { LanguageSwitch } from '../components/LanguageSwitch';

export const LoginPage: React.FC = () => {
  const { login, language, theme, setTheme, t } = useApp();
  const navigate = useNavigate();

  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [showPw, setShowPw] = useState(false);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const [showForgot, setShowForgot] = useState(false);
  const [resetEmail, setResetEmail] = useState('');
  const [resetMsg, setResetMsg] = useState<string | null>(null);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setLoading(true);
    try {
      const { data } = await api.post('/auth/login', { email: email.trim(), password });
      await login(data.access_token, data.user);
      navigate(data.user.role === 'admin' ? '/admin' : '/dashboard');
    } catch (err) {
      setError(getApiErrorMessage(err));
    } finally {
      setLoading(false);
    }
  };

  const handleForgot = async (e: React.FormEvent) => {
    e.preventDefault();
    setResetMsg(null);
    try {
      const { data } = await api.post('/auth/forgot-password', { email: resetEmail.trim() });
      setResetMsg(data.message);
    } catch (err) {
      setResetMsg(getApiErrorMessage(err));
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-b from-sky-50 via-white to-blue-100/70 dark:from-navy-950 dark:via-navy-900 dark:to-slate-950 flex flex-col">
      {/* Top Bar: Clean brand + prominent 2-option flag language switch */}
      <header className="flex flex-wrap items-center justify-between gap-3 px-5 py-4 md:px-8">
        <div className="flex items-center gap-2.5">
          <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-blue-600 text-white shadow-md">
            <Shield className="h-6 w-6" strokeWidth={2.25} />
          </div>
          <span className="text-xl font-extrabold tracking-tight text-blue-700 dark:text-white">
            {t.appName}
          </span>
        </div>

        <div className="flex items-center gap-2">
          <LanguageSwitch />
          <button
            type="button"
            onClick={() => void setTheme(theme === 'dark' ? 'light' : 'dark')}
            className="inline-flex h-10 w-10 items-center justify-center rounded-xl border border-slate-200 bg-white text-slate-700 dark:border-slate-700 dark:bg-navy-900 dark:text-slate-200"
            aria-label="Toggle theme"
          >
            {theme === 'dark' ? <Sun className="h-5 w-5 text-amber-400" /> : <Moon className="h-5 w-5" />}
          </button>
        </div>
      </header>

      <div className="flex flex-1 flex-col items-center justify-center px-4 pb-10">
        <div className="w-full max-w-md space-y-5">
          <div className="rounded-3xl border border-blue-100 bg-white p-7 shadow-xl shadow-blue-900/5 md:p-8 dark:border-slate-800 dark:bg-navy-900">
            {!showForgot ? (
              <>
                <div className="mb-6 text-center">
                  <h1 className="text-2xl font-extrabold text-slate-900 dark:text-white">
                    {t.auth.signInBtn}
                  </h1>
                  <p className="mt-1.5 text-sm text-slate-500 dark:text-slate-400">
                    {t.auth.signInSubtitle}
                  </p>
                </div>

                {error && (
                  <div className="mb-4 flex items-center gap-2 rounded-xl border border-red-200 bg-red-50 p-3 text-sm font-medium text-red-700 dark:border-red-800 dark:bg-red-950/40 dark:text-red-300">
                    <AlertCircle className="h-5 w-5 shrink-0" />
                    {error}
                  </div>
                )}

                <form onSubmit={handleSubmit} className="space-y-4">
                  <div>
                    <label className="mb-1.5 block text-sm font-bold text-slate-800 dark:text-slate-200">
                      {t.auth.email}
                    </label>
                    <div className="relative">
                      <Mail className="absolute left-3.5 top-3.5 h-5 w-5 text-slate-400" />
                      <input
                        type="email"
                        required
                        value={email}
                        onChange={(e) => setEmail(e.target.value)}
                        className="cs-input py-3 pl-11 text-base"
                        placeholder={language === 'te' ? 'మీ ఇమెయిల్‌ను నమోదు చేయండి' : 'you@example.com'}
                      />
                    </div>
                  </div>

                  <div>
                    <label className="mb-1.5 block text-sm font-bold text-slate-800 dark:text-slate-200">
                      {t.auth.password}
                    </label>
                    <div className="relative">
                      <Lock className="absolute left-3.5 top-3.5 h-5 w-5 text-slate-400" />
                      <input
                        type={showPw ? 'text' : 'password'}
                        required
                        value={password}
                        onChange={(e) => setPassword(e.target.value)}
                        className="cs-input py-3 pl-11 pr-11 text-base"
                        placeholder={language === 'te' ? 'మీ పాస్‌వర్డ్‌ను నమోదు చేయండి' : 'Enter your password'}
                      />
                      <button
                        type="button"
                        onClick={() => setShowPw((v) => !v)}
                        className="absolute right-3 top-3 text-slate-400 hover:text-slate-600"
                        aria-label={showPw ? 'Hide password' : 'Show password'}
                      >
                        {showPw ? <EyeOff className="h-5 w-5" /> : <Eye className="h-5 w-5" />}
                      </button>
                    </div>
                  </div>

                  <button
                    type="submit"
                    disabled={loading}
                    className="w-full rounded-2xl bg-blue-600 py-3.5 text-base font-extrabold text-white shadow-md transition hover:bg-blue-700 disabled:opacity-60"
                  >
                    {loading ? t.common.loading : t.auth.signInBtn}
                  </button>
                </form>

                <div className="mt-5 flex flex-col items-center gap-2 text-sm">
                  <button
                    type="button"
                    onClick={() => {
                      setShowForgot(true);
                      setResetEmail(email);
                      setResetMsg(null);
                    }}
                    className="font-semibold text-blue-600 hover:underline dark:text-blue-400"
                  >
                    {t.auth.forgotPassword}
                  </button>
                  <p className="text-slate-600 dark:text-slate-400">
                    {t.auth.noAccount}{' '}
                    <Link to="/register" className="font-bold text-blue-600 hover:underline dark:text-blue-400">
                      {t.nav.register}
                    </Link>
                  </p>
                </div>
              </>
            ) : (
              <>
                <h2 className="text-xl font-bold text-slate-900 dark:text-white">{t.auth.forgotTitle}</h2>
                <p className="mt-1 mb-4 text-sm text-slate-500 dark:text-slate-400">{t.auth.forgotSubtitle}</p>
                <form onSubmit={handleForgot} className="space-y-4">
                  <input
                    type="email"
                    required
                    value={resetEmail}
                    onChange={(e) => setResetEmail(e.target.value)}
                    className="cs-input py-3 text-base"
                    placeholder="you@example.com"
                  />
                  <button type="submit" className="cs-btn-primary w-full py-3 text-base">
                    {t.auth.sendResetBtn}
                  </button>
                </form>
                {resetMsg && (
                  <p className="mt-3 flex items-start gap-2 rounded-xl bg-emerald-500/10 p-3 text-xs text-emerald-700 dark:text-emerald-300">
                    <CheckCircle2 className="mt-0.5 h-4 w-4 shrink-0" />
                    {resetMsg}
                  </p>
                )}
                <button
                  type="button"
                  onClick={() => setShowForgot(false)}
                  className="mt-4 w-full text-sm font-semibold text-blue-600 hover:underline dark:text-blue-400"
                >
                  {t.common.back}
                </button>
              </>
            )}
          </div>

          {/* Direct CALL 1930 button — NO registration/login required! */}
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
