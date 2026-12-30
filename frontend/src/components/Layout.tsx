import React, { useEffect, useState } from 'react';
import { NavLink, Outlet, useNavigate } from 'react-router-dom';
import {
  Bell,
  BookOpen,
  Check,
  FileWarning,
  Globe,
  History,
  Home,
  Image as ImageIcon,
  LayoutDashboard,
  Link2,
  LogOut,
  MessageSquareWarning,
  Moon,
  PhoneCall,
  QrCode,
  Settings,
  Shield,
  Sun,
  FileText,
} from 'lucide-react';
import { useApp } from '../context/AppContext';
import api from '../services/api';

interface AppNotification {
  id: number;
  notification_type: string;
  title: string;
  message: string;
  channel: string;
  delivery_status: string;
  is_read: boolean;
  created_at: string;
}

export const Layout: React.FC = () => {
  const { user, language, theme, setLanguage, setTheme, logout, t } = useApp();
  const navigate = useNavigate();
  const [notifOpen, setNotifOpen] = useState(false);
  const [notifs, setNotifs] = useState<AppNotification[]>([]);
  const [unread, setUnread] = useState(0);

  const loadNotifications = async () => {
    try {
      const { data } = await api.get('/notifications');
      setNotifs(data.items || []);
      setUnread(data.unread_count || 0);
    } catch {
      // ignore
    }
  };

  useEffect(() => {
    if (user) void loadNotifications();
  }, [user]);

  const markRead = async (id: number) => {
    try {
      await api.post(`/notifications/${id}/read`);
      setNotifs((prev) => prev.map((n) => (n.id === id ? { ...n, is_read: true } : n)));
      setUnread((prev) => Math.max(0, prev - 1));
    } catch {
      // ignore
    }
  };

  const handleLogout = async () => {
    await logout();
    navigate('/login');
  };

  const navItems = [
    { to: '/dashboard', label: t.nav.home, icon: Home },
    { to: '/scan/sms', label: t.nav.smsScan, icon: MessageSquareWarning },
    { to: '/scan/url', label: t.nav.urlScan, icon: Link2 },
    { to: '/scan/image', label: t.nav.imageScan, icon: ImageIcon },
    { to: '/scan/qr', label: t.nav.qrScan, icon: QrCode },
    { to: '/guides', label: t.nav.guides, icon: BookOpen },
    { to: '/scammed', label: t.nav.scammed, icon: FileWarning },
    { to: '/history', label: t.nav.history, icon: History },
    { to: '/reports', label: t.nav.reports, icon: FileText },
    { to: '/settings', label: t.nav.settings, icon: Settings },
  ];

  const mobileBottomItems = [
    { to: '/dashboard', label: t.nav.home, icon: Home },
    { to: '/history', label: t.nav.history, icon: History },
    { to: '/reports', label: t.nav.reports, icon: FileText },
    { to: '/settings', label: t.nav.settings, icon: Settings },
  ];

  const linkClass = ({ isActive }: { isActive: boolean }) =>
    `flex items-center gap-3 rounded-xl px-3 py-2.5 text-sm font-medium transition ${
      isActive
        ? 'bg-blue-600 text-white shadow-sm'
        : 'text-slate-600 hover:bg-slate-100 hover:text-slate-900 dark:text-slate-300 dark:hover:bg-navy-800 dark:hover:text-white'
    }`;

  return (
    <div className="min-h-screen bg-slate-50 dark:bg-navy-950">
      {/* Desktop Sidebar */}
      <aside className="fixed inset-y-0 left-0 z-30 hidden w-64 flex-col border-r border-slate-200 bg-white dark:border-slate-800/80 dark:bg-navy-900 lg:flex">
        <div className="flex items-center gap-3 border-b border-slate-200 px-5 py-4 dark:border-slate-800/80">
          <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-gradient-to-br from-blue-600 to-cyan-500 text-white shadow-lg shadow-blue-500/20">
            <Shield className="h-5 w-5" />
          </div>
          <div>
            <p className="text-base font-extrabold tracking-tight text-slate-900 dark:text-white">
              {t.appName}
            </p>
            <p className="text-[11px] font-medium text-slate-500 dark:text-slate-400">
              Fraud Defense Platform
            </p>
          </div>
        </div>

        <nav className="flex-1 space-y-1 overflow-y-auto px-3 py-4">
          {navItems.map((item) => {
            const Icon = item.icon;
            return (
              <NavLink key={item.to} to={item.to} className={linkClass}>
                <Icon className="h-4 w-4 shrink-0" />
                <span className="truncate">{item.label}</span>
              </NavLink>
            );
          })}

          {user?.role === 'admin' && (
            <div className="pt-3 mt-3 border-t border-slate-200 dark:border-slate-800">
              <NavLink to="/admin" className={linkClass}>
                <LayoutDashboard className="h-4 w-4 shrink-0" />
                <span>{t.nav.admin}</span>
              </NavLink>
            </div>
          )}
        </nav>

        <div className="border-t border-slate-200 p-3 dark:border-slate-800/80">
          <div className="mb-2 rounded-xl bg-red-500/10 p-2.5 text-xs text-red-700 dark:text-red-300">
            <div className="flex items-center gap-1.5 font-bold">
              <PhoneCall className="h-3.5 w-3.5" />
              Helpline: 1930
            </div>
            <a
              href="https://cybercrime.gov.in/"
              target="_blank"
              rel="noopener noreferrer"
              className="mt-0.5 block underline opacity-90 hover:opacity-100"
            >
              cybercrime.gov.in
            </a>
          </div>
          <button
            type="button"
            onClick={handleLogout}
            className="flex w-full items-center gap-3 rounded-xl px-3 py-2 text-sm font-medium text-slate-600 transition hover:bg-slate-100 hover:text-red-600 dark:text-slate-400 dark:hover:bg-navy-800 dark:hover:text-red-400"
          >
            <LogOut className="h-4 w-4" />
            <span>{t.nav.logout}</span>
          </button>
        </div>
      </aside>

      {/* Main Content Area */}
      <div className="flex min-h-screen flex-col lg:pl-64">
        {/* Top Bar */}
        <header className="sticky top-0 z-20 flex h-16 items-center justify-between border-b border-slate-200 bg-white/90 px-4 backdrop-blur dark:border-slate-800/80 dark:bg-navy-900/90 md:px-6">
          <div className="flex items-center gap-2.5 lg:hidden">
            <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-gradient-to-br from-blue-600 to-cyan-500 text-white">
              <Shield className="h-4 w-4" />
            </div>
            <span className="font-bold text-slate-900 dark:text-white">{t.appName}</span>
          </div>

          <div className="hidden items-center gap-2 text-xs font-medium text-amber-700 dark:text-amber-300 md:flex">
            <PhoneCall className="h-3.5 w-3.5" />
            <span>{t.common.helplineBanner}</span>
          </div>

          <div className="flex items-center gap-2">
            {/* Language Switcher */}
            <button
              type="button"
              onClick={() => void setLanguage(language === 'en' ? 'te' : 'en')}
              className="inline-flex items-center gap-1.5 rounded-xl border border-slate-200 bg-slate-50 px-3 py-1.5 text-xs font-semibold text-slate-700 transition hover:bg-slate-100 dark:border-slate-700 dark:bg-navy-850 dark:text-slate-200 dark:hover:bg-navy-800"
              title="Switch Language / భాష మార్చండి"
            >
              <Globe className="h-3.5 w-3.5 text-blue-500" />
              {language === 'en' ? 'తెలుగు' : 'English'}
            </button>

            {/* Notifications Bell */}
            <div className="relative">
              <button
                type="button"
                onClick={() => {
                  const next = !notifOpen;
                  setNotifOpen(next);
                  if (next) void loadNotifications();
                }}
                className="relative inline-flex h-8 w-8 items-center justify-center rounded-xl border border-slate-200 bg-slate-50 text-slate-700 transition hover:bg-slate-100 dark:border-slate-700 dark:bg-navy-850 dark:text-slate-200 dark:hover:bg-navy-800"
                aria-label="Notifications"
              >
                <Bell className="h-4 w-4" />
                {unread > 0 && (
                  <span className="absolute -right-1 -top-1 flex h-4 min-w-[16px] items-center justify-center rounded-full bg-red-500 px-1 text-[10px] font-bold text-white">
                    {unread > 9 ? '9+' : unread}
                  </span>
                )}
              </button>

              {notifOpen && (
                <div className="cs-card absolute right-0 top-10 z-50 w-80 max-w-[90vw] bg-white p-3 shadow-2xl dark:bg-navy-900">
                  <div className="mb-2 flex items-center justify-between border-b border-slate-200 pb-2 dark:border-slate-800">
                    <span className="text-xs font-bold text-slate-900 dark:text-white">
                      {t.settings.notifications} ({unread})
                    </span>
                    <button
                      type="button"
                      onClick={() => setNotifOpen(false)}
                      className="text-[11px] font-medium text-blue-600 dark:text-blue-400"
                    >
                      Close
                    </button>
                  </div>
                  <div className="max-h-72 space-y-2 overflow-y-auto">
                    {notifs.length === 0 ? (
                      <p className="py-4 text-center text-xs text-slate-500">No notifications yet.</p>
                    ) : (
                      notifs.slice(0, 12).map((n) => (
                        <div
                          key={n.id}
                          className={`rounded-xl border p-2.5 text-xs ${
                            n.is_read
                              ? 'border-slate-200 opacity-75 dark:border-slate-800'
                              : 'border-blue-500/30 bg-blue-500/5'
                          }`}
                        >
                          <div className="flex items-start justify-between gap-2">
                            <p className="font-semibold text-slate-900 dark:text-white">{n.title}</p>
                            {!n.is_read && (
                              <button
                                type="button"
                                onClick={() => void markRead(n.id)}
                                className="rounded p-0.5 text-blue-600 hover:bg-blue-500/15 dark:text-blue-400"
                                title="Mark as read"
                              >
                                <Check className="h-3.5 w-3.5" />
                              </button>
                            )}
                          </div>
                          <p className="mt-1 text-[11px] leading-snug text-slate-600 dark:text-slate-300">
                            {n.message}
                          </p>
                          <p className="mt-1 text-[10px] text-slate-400">
                            {new Date(n.created_at).toLocaleString()} • {n.channel}
                          </p>
                        </div>
                      ))
                    )}
                  </div>
                </div>
              )}
            </div>

            {/* Theme Switcher */}
            <button
              type="button"
              onClick={() => void setTheme(theme === 'dark' ? 'light' : 'dark')}
              className="inline-flex h-8 w-8 items-center justify-center rounded-xl border border-slate-200 bg-slate-50 text-slate-700 transition hover:bg-slate-100 dark:border-slate-700 dark:bg-navy-850 dark:text-slate-200 dark:hover:bg-navy-800"
              aria-label="Toggle Theme"
            >
              {theme === 'dark' ? <Sun className="h-4 w-4 text-amber-400" /> : <Moon className="h-4 w-4 text-slate-600" />}
            </button>

            {user && (
              <div className="hidden items-center gap-2 rounded-xl border border-slate-200 px-2.5 py-1 sm:flex dark:border-slate-800">
                <div className="flex h-6 w-6 items-center justify-center rounded-full bg-blue-600 text-xs font-bold text-white">
                  {user.full_name.charAt(0).toUpperCase()}
                </div>
                <span className="max-w-[130px] truncate text-xs font-medium text-slate-700 dark:text-slate-200">
                  {user.full_name}
                </span>
                {user.role === 'admin' && (
                  <span className="rounded bg-blue-500/15 px-1.5 py-0.5 text-[10px] font-bold uppercase text-blue-600 dark:text-blue-300">
                    Admin
                  </span>
                )}
              </div>
            )}
          </div>
        </header>

        {/* Page Container */}
        <main className="mx-auto w-full max-w-6xl flex-1 px-4 py-6 pb-24 md:px-6 lg:pb-8">
          <Outlet />
        </main>

        {/* Mobile Bottom Navigation (matches PDF p.5 layout: Home | History | Reports | Settings) */}
        <nav className="fixed inset-x-0 bottom-0 z-30 flex items-center justify-around border-t border-slate-200 bg-white py-2 dark:border-slate-800 dark:bg-navy-900 lg:hidden">
          {mobileBottomItems.map((item) => {
            const Icon = item.icon;
            return (
              <NavLink
                key={item.to}
                to={item.to}
                className={({ isActive }) =>
                  `flex flex-col items-center gap-0.5 px-3 py-1 text-[11px] font-medium ${
                    isActive ? 'text-blue-600 dark:text-blue-400' : 'text-slate-500 dark:text-slate-400'
                  }`
                }
              >
                <Icon className="h-5 w-5" />
                <span>{item.label}</span>
              </NavLink>
            );
          })}
        </nav>
      </div>
    </div>
  );
};
