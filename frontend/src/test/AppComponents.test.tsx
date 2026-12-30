import React from 'react';
import { describe, expect, it } from 'vitest';
import { render, screen } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import { AppProvider } from '../context/AppContext';
import { RiskBadge, RiskScoreGauge } from '../components/RiskBadge';
import { getTranslations } from '../i18n/translations';
import { LoginPage } from '../pages/LoginPage';

const renderWithProviders = (ui: React.ReactElement) =>
  render(
    <AppProvider>
      <MemoryRouter>{ui}</MemoryRouter>
    </AppProvider>
  );

describe('RiskBadge & RiskScoreGauge', () => {
  it('renders LOW, MEDIUM, HIGH, and UNCERTAIN badges accurately', () => {
    const { rerender } = renderWithProviders(<RiskBadge level="HIGH" />);
    expect(screen.getByText('HIGH')).toBeInTheDocument();

    rerender(
      <AppProvider>
        <MemoryRouter>
          <RiskBadge level="MEDIUM" />
        </MemoryRouter>
      </AppProvider>
    );
    expect(screen.getByText('MEDIUM')).toBeInTheDocument();

    rerender(
      <AppProvider>
        <MemoryRouter>
          <RiskBadge level="LOW" isUncertain />
        </MemoryRouter>
      </AppProvider>
    );
    expect(screen.getByText('UNCERTAIN')).toBeInTheDocument();
  });

  it('displays numeric risk score out of 100', () => {
    renderWithProviders(<RiskScoreGauge score={84} level="HIGH" />);
    expect(screen.getByText('84')).toBeInTheDocument();
    expect(screen.getByText('/100')).toBeInTheDocument();
  });
});

describe('Telugu & English Translations', () => {
  it('contains genuine Telugu Unicode strings across critical modules', () => {
    const te = getTranslations('te');
    expect(/[\u0C00-\u0C7F]/.test(te.dashboard.messagesChecked)).toBe(true);
    expect(/[\u0C00-\u0C7F]/.test(te.scanner.smsTitle)).toBe(true);
    expect(/[\u0C00-\u0C7F]/.test(te.scammed.title)).toBe(true);
    expect(/[\u0C00-\u0C7F]/.test(te.settings.title)).toBe(true);
  });
});

describe('LoginPage', () => {
  it('renders CyberShield AI branding, form fields, and 1930 helpline', () => {
    renderWithProviders(<LoginPage />);
    expect(screen.getByText('CyberShield AI')).toBeInTheDocument();
    expect(screen.getByPlaceholderText('you@example.com')).toBeInTheDocument();
    expect(screen.getByText(/1930/)).toBeInTheDocument();
  });
});
