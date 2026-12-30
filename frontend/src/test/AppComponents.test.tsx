import React from 'react';
import { describe, expect, it } from 'vitest';
import { fireEvent, render, screen } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import { AppProvider } from '../context/AppContext';
import { RiskBadge, RiskScoreGauge } from '../components/RiskBadge';
import { LanguageSwitch } from '../components/LanguageSwitch';
import { EmergencyCallBar } from '../components/EmergencyCallBar';
import { ScanResultCard } from '../components/ScanResultCard';
import { ScamIllustrations } from '../components/ScamIllustrations';
import { getTranslations } from '../i18n/translations';
import { LoginPage } from '../pages/LoginPage';
import type { ScanResult } from '../types';

const renderWithProviders = (ui: React.ReactElement) =>
  render(
    <AppProvider>
      <MemoryRouter>{ui}</MemoryRouter>
    </AppProvider>
  );

const sampleHighResult: ScanResult = {
  scan_id: 1,
  scan_type: 'sms',
  input_summary: 'URGENT CBI digital arrest scam',
  risk_score: 96,
  risk_level: 'HIGH',
  prediction_label: 'fraud',
  scam_category: 'digital_arrest',
  scam_category_label_en: 'Digital Arrest Scam',
  scam_category_label_te: 'డిజిటల్ అరెస్ట్ మోసం',
  model_confidence: 0.97,
  model_name: 'SMS TF-IDF + LogisticRegression v1.0.0',
  is_uncertain: false,
  language: 'en',
  explanation: 'Matched digital arrest pattern.',
  explanation_en: 'Matched digital arrest pattern.',
  explanation_te: 'డిజిటల్ అరెస్ట్ సంకేతం గుర్తించబడింది.',
  recommendation: 'Do not pay or share OTP.',
  recommendation_en: 'Do not pay or share OTP.',
  recommendation_te: 'డబ్బు పంపవద్దు.',
  indicators: [],
  suspicious_keywords: ['digital arrest'],
  extracted_details: {},
  disclaimer: 'Probabilistic prediction.',
  inference_ms: 1.2,
  created_at: new Date().toISOString(),
};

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

describe('Accessibility Controls', () => {
  it('renders English/Telugu two-option switch and switches immediately', () => {
    renderWithProviders(<LanguageSwitch />);
    const teBtn = screen.getByRole('button', { name: /తెలుగు/ });
    const enBtn = screen.getByRole('button', { name: /English/ });
    expect(enBtn).toBeInTheDocument();
    expect(teBtn).toBeInTheDocument();
    fireEvent.click(teBtn);
    expect(teBtn).toHaveAttribute('aria-pressed', 'true');
    // Switch back to default English so other tests start clean
    fireEvent.click(enBtn);
  });

  it('renders direct tel:1930 emergency call button without a form', () => {
    renderWithProviders(<EmergencyCallBar showFamily={false} />);
    const callLink = screen.getByRole('link', { name: /1930/ });
    expect(callLink).toHaveAttribute('href', 'tel:1930');
  });

  it('defaults ScanResultCard to Simple Mode hiding ML model name and reveals it in Advanced Mode', () => {
    renderWithProviders(<ScanResultCard result={sampleHighResult} />);
    expect(screen.getByText(/STOP! Don't pay\. Don't share OTP\./)).toBeInTheDocument();
    expect(screen.getByRole('button', { name: /Listen/ })).toBeInTheDocument();
    expect(screen.queryByText(/SMS TF-IDF \+ LogisticRegression/)).not.toBeInTheDocument();

    fireEvent.click(screen.getByRole('button', { name: /Advanced Mode/ }));
    expect(screen.getByText(/SMS TF-IDF \+ LogisticRegression/)).toBeInTheDocument();
  });

  it('renders 3-step picture scam education captions', () => {
    renderWithProviders(<ScamIllustrations categoryId="digital_arrest" />);
    expect(screen.getByText(/1\. How it begins/)).toBeInTheDocument();
    expect(screen.getByText(/2\. The trick/)).toBeInTheDocument();
    expect(screen.getByText(/3\. Stay safe/)).toBeInTheDocument();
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
  it('renders CyberShield AI branding, form fields, language switch, and direct 1930 link', () => {
    renderWithProviders(<LoginPage />);
    expect(screen.getByText('CyberShield AI')).toBeInTheDocument();
    expect(screen.getByPlaceholderText('you@example.com')).toBeInTheDocument();
    expect(screen.getByRole('link', { name: /1930/ })).toHaveAttribute('href', 'tel:1930');
  });
});
