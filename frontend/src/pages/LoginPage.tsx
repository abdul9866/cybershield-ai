import React, { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { AlertCircle, CheckCircle2, Globe, Lock, Mail, Moon, Shield, Sun } from 'lucide-react';
import api, { getApiErrorMessage } from '../services/api';
import { useApp } from '../context/AppContext';

export const LoginPage: React.FC = () => {
  const { login, language, theme, setLanguage, setTheme, t } = useApp();
  const navigate = useNavigate();

  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  // Forgot password state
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
    <div className="min-h-screen bg-gradient-to-br from-slate-100 via-white to-blue-50 dark:from-navy-950 dark:via-navy-900 dark:to-slate-950 flex flex-col">
      <div className="flex items-center justify-end gap-2 p-4">
        <button
          type="button"
          onClick={() => void setLanguage(language === 'en' ? 'te' : 'en')}
          className="inline-flex items-center gap-1.5 rounded-xl border border-slate-200 bg-white px-3 py-1.5 text-xs font-semibold text-slate-700 dark:border-slate-700 dark:bg-navy-900 dark:text-slate-200"
        >
          <Globe className="h-3.5 w-3.5 text-blue-500" />
          {language === 'en' ? 'తెలుగు' : 'English'}
        </button>
        <button
          type="button"
          onClick={() => void setTheme(theme === 'dark' ? 'light' : 'dark')}
          className="inline-flex h-8 w-8 items-center justify-center rounded-xl border border-slate-200 bg-white dark:border-slate-700 dark:bg-navy-900"
        >
          {theme === 'dark' ? <Sun className="h-4 w-4 text-amber-400" /> : <Moon className="h-4 w-4 text-slate-600" />}
        </button>
      </div>

      <div className="flex flex-1 items-center justify-center px-4 pb-12">
        <div className="w-full max-w-md space-y-6">
          <div className="text-center space-y-2">
            <div className="mx-auto flex h-14 w-14 items-center justify-center rounded-2xl bg-gradient-to-br from-blue-600 to-cyan-500 text-white shadow-xl shadow-blue-500/25">
              <Shield className="h-8 w-8" />
            </div>
            <h1 className="text-3xl font-extrabold tracking-tight text-slate-900 dark:text-white">
              {t.appName}
            </h1>
            <p className="text-sm text-slate-600 dark:text-slate-400">{t.appSubtitle}</p>
          </div>

          <div className="cs-card p-6 md:p-7">
            {!showForgot ? (
              <>
                <div className="mb-5">
                  <h2 className="text-xl font-bold text-slate-900 dark:text-white">{t.auth.welcomeBack}</h2>
                  <p className="mt-1 text-xs text-slate-500 dark:text-slate-400">{t.auth.signInSubtitle}</p>
                </div>

                {error && (
                  <div className="mb-4 flex items-center gap-2 rounded-xl border border-red-500/30 bg-red-500/10 p-3 text-xs font-medium text-red-600 dark:text-red-400">
                    <AlertCircle className="h-4 w-4 shrink-0" />
                    {error}
                  </div>
                )}

                <form onSubmit={handleSubmit} className="space-y-4">
                  <div>
                    <label className="mb-1.5 block text-xs font-semibold text-slate-700 dark:text-slate-300">
                      {t.auth.email}
                    </label>
                    <div className="relative">
                      <Mail className="absolute left-3 top-3 h-4 w-4 text-slate-400" />
                      <input
                        type="email"
                        required
                        value={email}
                        onChange={(e) => setEmail(e.target.value)}
                        className="cs-input pl-9"
                        placeholder="you@example.com"
                      />
                    </div>
                  </div>

                  <div>
                    <div className="mb-1.5 flex items-center justify-between">
                      <label className="text-xs font-semibold text-slate-700 dark:text-slate-300">
                        {t.auth.password}
                      </label>
                      <button
                        type="button"
                        onClick={() => {
                          setShowForgot(true);
                          setResetEmail(email);
                          setResetMsg(null);
                        }}
                        className="text-xs font-medium text-blue-600 hover:underline dark:text-blue-400"
                      >
                        {t.auth.forgotPassword}
                      </button>
                    </div>
                    <div className="relative">
                      <Lock className="absolute left-3 top-3 h-4 w-4 text-slate-400" />
                      <input
                        type="password"
                        required
                        value={password}
                        onChange={(e) => setPassword(e.target.value)}
                        className="cs-input pl-9"
                        placeholder="••••••••"
                      />
                    </div>
                  </div>

                  <button type="submit" disabled={loading} className="cs-btn-primary w-full py-2.5">
                    {loading ? t.common.loading : t.auth.signInBtn}
                  </button>
                </form>

                <p className="mt-5 text-center text-xs text-slate-600 dark:text-slate-400">
                  {t.auth.noAccount}{' '}
                  <Link to="/register" className="font-semibold text-blue-600 hover:underline dark:text-blue-400">
                    {t.nav.register}
                  </Link>
                </p>
              </>
            ) : (
              <>
                <h2 className="text-lg font-bold text-slate-900 dark:text-white">{t.auth.forgotTitle}</h2>
                <p className="mt-1 mb-4 text-xs text-slate-500 dark:text-slate-400">{t.auth.forgotSubtitle}</p>
                <form onSubmit={handleForgot} className="space-y-4">
                  <input
                    type="email"
                    required
                    value={resetEmail}
                    onChange={(e) => setResetEmail(e.target.value)}
                    className="cs-input"
                    placeholder="you@example.com"
                  />
                  <button type="submit" className="cs-btn-primary w-full">
                    {t.auth.sendResetBtn}
                  </button>
                </form>
                {resetMsg && (
                  <p className="mt-3 flex items-start gap-2 rounded-xl bg-emerald-500/10 p-3 text-xs text-emerald-700 dark:text-emerald-300">
                    <CheckCircle2 className="h-4 w-4 shrink-0 mt-0.5" />
                    {resetMsg}
                  </p>
                )}
                <button
                  type="button"
                  onClick={() => setShowForgot(false)}
                  className="mt-4 w-full text-xs font-medium text-blue-600 hover:underline dark:text-blue-400"
                >
                  {t.common.back}
                </button>
              </>
            )}
          </div>

          <p className="text-center text-xs text-slate-500 dark:text-slate-400">
            {t.common.helplineBanner}
          </p>
        </div>
      </div>
    </div>
  );
};
