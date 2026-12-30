import React, { useEffect, useState } from 'react';
import { NavLink, Outlet, useNavigate } from 'react-router-dom';
import {
  Bell,
  BookOpen,
  Check,
  Clock,
  FileText,
  Home,
  Image as ImageIcon,
  LayoutDashboard,
  Link as LinkIcon,
  LogOut,
  MessageSquare,
  Moon,
  Phone,
  QrCode,
  Settings,
  Shield,
  ShieldAlert,
  Sun,
} from 'lucide-react';
import { useApp } from '../context/AppContext';
import { LanguageSwitch } from './LanguageSwitch';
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
    { to: '/dashboard', label: t.nav.home, icon: Home, tile: 'bg-blue-100 text-blue-700 dark:bg-blue-900/50 dark:text-blue-300' },
    { to: '/scan/sms', label: t.nav.smsScan, icon: MessageSquare, tile: 'bg-indigo-100 text-indigo-700 dark:bg-indigo-900/50 dark:text-indigo-300' },
    { to: '/scan/url', label: t.nav.urlScan, icon: LinkIcon, tile: 'bg-cyan-100 text-cyan-700 dark:bg-cyan-900/50 dark:text-cyan-300' },
    { to: '/scan/image', label: t.nav.imageScan, icon: ImageIcon, tile: 'bg-violet-100 text-violet-700 dark:bg-violet-900/50 dark:text-violet-300' },
    { to: '/scan/qr', label: t.nav.qrScan, icon: QrCode, tile: 'bg-emerald-100 text-emerald-700 dark:bg-emerald-900/50 dark:text-emerald-300' },
    { to: '/guides', label: t.nav.guides, icon: BookOpen, tile: 'bg-amber-100 text-amber-700 dark:bg-amber-900/50 dark:text-amber-300' },
    { to: '/scammed', label: t.nav.scammed, icon: ShieldAlert, tile: 'bg-red-100 text-red-700 dark:bg-red-900/50 dark:text-red-300' },
    { to: '/history', label: t.nav.history, icon: Clock, tile: 'bg-sky-100 text-sky-700 dark:bg-sky-900/50 dark:text-sky-300' },
    { to: '/reports', label: t.nav.reports, icon: FileText, tile: 'bg-orange-100 text-orange-700 dark:bg-orange-900/50 dark:text-orange-300' },
    { to: '/settings', label: t.nav.settings, icon: Settings, tile: 'bg-slate-200 text-slate-700 dark:bg-slate-800 dark:text-slate-300' },
  ];

  const mobileBottomItems = [
    { to: '/dashboard', label: t.nav.home, icon: Home },
    { to: '/guides', label: language === 'te' ? 'గైడ్లు' : 'Guides', icon: BookOpen },
    { to: '/history', label: t.nav.history, icon: Clock },
    { to: '/settings', label: t.nav.settings, icon: Settings },
  ];

  const linkClass = ({ isActive }: { isActive: boolean }) =>
    `flex items-center gap-3 rounded-2xl px-2.5 py-2 text-sm font-bold transition ${
      isActive
        ? 'bg-blue-600 text-white shadow-md shadow-blue-600/20'
        : 'text-slate-700 hover:bg-slate-100 hover:text-slate-950 dark:text-slate-200 dark:hover:bg-navy-800 dark:hover:text-white'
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

        <nav className="flex-1 space-y-1.5 overflow-y-auto px-3 py-4">
          {navItems.map((item) => {
            const Icon = item.icon;
            return (
              <NavLink key={item.to} to={item.to} className={linkClass}>
                {({ isActive }) => (
                  <>
                    <span
                      className={`flex h-9 w-9 shrink-0 items-center justify-center rounded-xl transition ${
                        isActive ? 'bg-white/20 text-white' : item.tile
                      }`}
                    >
                      <Icon className="h-5 w-5" strokeWidth={2.3} />
                    </span>
                    <span className="truncate">{item.label}</span>
                  </>
                )}
              </NavLink>
            );
          })}

          {user?.role === 'admin' && (
            <div className="mt-3 border-t border-slate-200 pt-3 dark:border-slate-800">
              <NavLink to="/admin" className={linkClass}>
                {({ isActive }) => (
                  <>
                    <span
                      className={`flex h-9 w-9 shrink-0 items-center justify-center rounded-xl ${
                        isActive
                          ? 'bg-white/20 text-white'
                          : 'bg-indigo-100 text-indigo-700 dark:bg-indigo-900/50 dark:text-indigo-300'
                      }`}
                    >
                      <LayoutDashboard className="h-5 w-5" strokeWidth={2.3} />
                    </span>
                    <span>{t.nav.admin}</span>
                  </>
                )}
              </NavLink>
            </div>
          )}
        </nav>

        <div className="border-t border-slate-200 p-3 dark:border-slate-800/80">
          <a
            href="tel:1930"
            className="mb-2 block rounded-xl bg-red-600 p-2.5 text-center text-xs font-extrabold text-white shadow-sm transition hover:bg-red-700"
          >
            <div className="flex items-center justify-center gap-1.5">
              <Phone className="h-4 w-4" strokeWidth={2.25} />
              {language === 'te' ? '1930 కి కాల్' : 'CALL 1930'}
            </div>
          </a>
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
            <Phone className="h-4 w-4" strokeWidth={2} />
            <span>{t.common.helplineBanner}</span>
          </div>

          <div className="flex items-center gap-2">
            {/* Simple Two-Option Flag Language Switch */}
            <LanguageSwitch compact />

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

        {/* Mobile Bottom Navigation — large touch icons + central red CALL 1930 button */}
        <nav className="fixed inset-x-0 bottom-0 z-30 grid grid-cols-5 items-center border-t-2 border-slate-200 bg-white py-1.5 shadow-lg dark:border-slate-800 dark:bg-navy-900 lg:hidden">
          {mobileBottomItems.slice(0, 2).map((item) => {
            const Icon = item.icon;
            return (
              <NavLink
                key={item.to}
                to={item.to}
                className={({ isActive }) =>
                  `flex flex-col items-center gap-0.5 py-1 text-[11px] font-bold ${
                    isActive ? 'text-blue-600 dark:text-blue-400' : 'text-slate-600 dark:text-slate-400'
                  }`
                }
              >
                <Icon className="h-6 w-6" strokeWidth={2.3} />
                <span>{item.label}</span>
              </NavLink>
            );
          })}

          <a
            href="tel:1930"
            className="mx-auto flex flex-col items-center justify-center gap-0.5 rounded-2xl bg-red-600 px-3 py-1.5 text-[10px] font-extrabold text-white shadow-md active:scale-95"
          >
            <Phone className="h-5 w-5" strokeWidth={2.5} />
            <span>1930</span>
          </a>

          {mobileBottomItems.slice(2).map((item) => {
            const Icon = item.icon;
            return (
              <NavLink
                key={item.to}
                to={item.to}
                className={({ isActive }) =>
                  `flex flex-col items-center gap-0.5 py-1 text-[11px] font-bold ${
                    isActive ? 'text-blue-600 dark:text-blue-400' : 'text-slate-600 dark:text-slate-400'
                  }`
                }
              >
                <Icon className="h-6 w-6" strokeWidth={2.3} />
                <span>{item.label}</span>
              </NavLink>
            );
          })}
        </nav>
      </div>
    </div>
  );
};
