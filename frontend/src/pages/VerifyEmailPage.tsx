import React, { useEffect, useState } from 'react';
import { Link, useSearchParams } from 'react-router-dom';
import { AlertCircle, CheckCircle2, Shield } from 'lucide-react';
import api, { getApiErrorMessage } from '../services/api';
import { LanguageSwitch } from '../components/LanguageSwitch';

export const VerifyEmailPage: React.FC = () => {
  const [params] = useSearchParams();
  const token = params.get('token') || '';
  const [status, setStatus] = useState<'loading' | 'success' | 'error'>(token ? 'loading' : 'error');
  const [message, setMessage] = useState(
    token ? 'Verifying your email address...' : 'Missing verification token in link.'
  );

  useEffect(() => {
    if (!token) return;
    api
      .post('/auth/verify-email', { token })
      .then((res) => {
        setStatus('success');
        setMessage(res.data?.message || 'Email address verified successfully.');
      })
      .catch((err) => {
        setStatus('error');
        setMessage(getApiErrorMessage(err, 'Invalid or expired verification token.'));
      });
  }, [token]);

  return (
    <div className="flex min-h-screen items-center justify-center bg-slate-50 px-4 dark:bg-navy-950">
      <div className="cs-card w-full max-w-md space-y-5 p-7 text-center">
        <div className="flex justify-center">
          <LanguageSwitch compact />
        </div>
        <div className="mx-auto flex h-12 w-12 items-center justify-center rounded-2xl bg-gradient-to-br from-blue-600 to-cyan-500 text-white">
          <Shield className="h-6 w-6" />
        </div>
        <h1 className="text-xl font-bold text-slate-900 dark:text-white">Email Verification</h1>

        {status === 'loading' && (
          <div className="flex justify-center py-4">
            <div className="h-7 w-7 animate-spin rounded-full border-4 border-blue-500 border-t-transparent" />
          </div>
        )}
        {status === 'success' && (
          <div className="flex items-center justify-center gap-2 rounded-xl bg-emerald-500/10 p-3 text-sm text-emerald-700 dark:text-emerald-300">
            <CheckCircle2 className="h-5 w-5 shrink-0" />
            <span>{message}</span>
          </div>
        )}
        {status === 'error' && (
          <div className="flex items-center justify-center gap-2 rounded-xl bg-red-500/10 p-3 text-sm text-red-600 dark:text-red-400">
            <AlertCircle className="h-5 w-5 shrink-0" />
            <span>{message}</span>
          </div>
        )}

        <Link to="/login" className="cs-btn-primary w-full">
          Go to Sign In
        </Link>
      </div>
    </div>
  );
};
