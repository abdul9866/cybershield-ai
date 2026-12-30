import React, { createContext, useCallback, useContext, useEffect, useState } from 'react';
import api, { TOKEN_KEY } from '../services/api';
import type { Language, Theme, User, UserSettings } from '../types';
import { getTranslations } from '../i18n/translations';

export type PresentationMode = 'simple' | 'advanced';

interface AppContextValue {
  user: User | null;
  settings: UserSettings | null;
  authLoading: boolean;
  language: Language;
  theme: Theme;
  presentationMode: PresentationMode;
  t: ReturnType<typeof getTranslations>;
  login: (token: string, user: User) => Promise<void>;
  logout: () => Promise<void>;
  refreshUser: () => Promise<void>;
  setLanguage: (lang: Language) => Promise<void>;
  setTheme: (theme: Theme) => Promise<void>;
  setPresentationMode: (mode: PresentationMode) => void;
  updateSettingsState: (s: UserSettings) => void;
}

const AppContext = createContext<AppContextValue | undefined>(undefined);

const LANG_KEY = 'cybershield_lang';
const THEME_KEY = 'cybershield_theme';
const MODE_KEY = 'cybershield_presentation_mode';

export const AppProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [user, setUser] = useState<User | null>(null);
  const [settings, setSettings] = useState<UserSettings | null>(null);
  const [authLoading, setAuthLoading] = useState<boolean>(true);
  const [language, setLanguageState] = useState<Language>(() => {
    const saved = localStorage.getItem(LANG_KEY);
    return saved === 'te' ? 'te' : 'en';
  });
  const [theme, setThemeState] = useState<Theme>(() => {
    const saved = localStorage.getItem(THEME_KEY);
    return saved === 'dark' ? 'dark' : 'light';
  });
  const [presentationMode, setPresentationModeState] = useState<PresentationMode>(() => {
    const saved = localStorage.getItem(MODE_KEY);
    return saved === 'advanced' ? 'advanced' : 'simple';
  });

  const setPresentationMode = useCallback((mode: PresentationMode) => {
    setPresentationModeState(mode);
    localStorage.setItem(MODE_KEY, mode);
  }, []);

  // Apply theme class to document root
  useEffect(() => {
    const root = document.documentElement;
    if (theme === 'dark') {
      root.classList.add('dark');
    } else {
      root.classList.remove('dark');
    }
    localStorage.setItem(THEME_KEY, theme);
  }, [theme]);

  useEffect(() => {
    localStorage.setItem(LANG_KEY, language);
    document.documentElement.lang = language;
  }, [language]);

  const loadSettingsAndSync = useCallback(async () => {
    try {
      const { data } = await api.get<UserSettings>('/settings');
      setSettings(data);
      if (data.language === 'en' || data.language === 'te') {
        setLanguageState(data.language);
      }
      if (data.theme === 'dark' || data.theme === 'light') {
        setThemeState(data.theme);
      }
    } catch {
      // Keep local defaults if settings endpoint unavailable
    }
  }, []);

  const refreshUser = useCallback(async () => {
    const token = localStorage.getItem(TOKEN_KEY);
    if (!token) {
      setUser(null);
      setSettings(null);
      setAuthLoading(false);
      return;
    }
    try {
      const { data } = await api.get<User>('/auth/me');
      setUser(data);
      await loadSettingsAndSync();
    } catch {
      localStorage.removeItem(TOKEN_KEY);
      setUser(null);
      setSettings(null);
    } finally {
      setAuthLoading(false);
    }
  }, [loadSettingsAndSync]);

  useEffect(() => {
    void refreshUser();
  }, [refreshUser]);

  const login = useCallback(
    async (token: string, loggedInUser: User) => {
      localStorage.setItem(TOKEN_KEY, token);
      setUser(loggedInUser);
      await loadSettingsAndSync();
    },
    [loadSettingsAndSync]
  );

  const logout = useCallback(async () => {
    try {
      await api.post('/auth/logout');
    } catch {
      // Best effort
    }
    localStorage.removeItem(TOKEN_KEY);
    setUser(null);
    setSettings(null);
  }, []);

  const setLanguage = useCallback(
    async (lang: Language) => {
      setLanguageState(lang);
      if (user) {
        try {
          const { data } = await api.put<UserSettings>('/settings', { language: lang });
          setSettings(data);
        } catch {
          // Non-blocking
        }
      }
    },
    [user]
  );

  const setTheme = useCallback(
    async (newTheme: Theme) => {
      setThemeState(newTheme);
      if (user) {
        try {
          const { data } = await api.put<UserSettings>('/settings', { theme: newTheme });
          setSettings(data);
        } catch {
          // Non-blocking
        }
      }
    },
    [user]
  );

  const value: AppContextValue = {
    user,
    settings,
    authLoading,
    language,
    theme,
    presentationMode,
    t: getTranslations(language),
    login,
    logout,
    refreshUser,
    setLanguage,
    setTheme,
    setPresentationMode,
    updateSettingsState: setSettings,
  };

  return <AppContext.Provider value={value}>{children}</AppContext.Provider>;
};

export function useApp(): AppContextValue {
  const ctx = useContext(AppContext);
  if (!ctx) {
    throw new Error('useApp must be used inside AppProvider');
  }
  return ctx;
}
