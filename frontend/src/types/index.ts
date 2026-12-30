export type Language = 'en' | 'te';
export type Theme = 'dark' | 'light';
export type RiskLevel = 'LOW' | 'MEDIUM' | 'HIGH';
export type ScanType = 'sms' | 'url' | 'image' | 'qr';

export interface User {
  id: number;
  email: string;
  role: 'user' | 'admin';
  is_active: boolean;
  email_verified: boolean;
  full_name: string;
  phone?: string | null;
  preferred_language: Language;
  created_at: string;
}

export interface UserSettings {
  language: Language;
  sms_scanning_enabled: boolean;
  high_risk_alerts: boolean;
  weekly_summary: boolean;
  family_alert_enabled: boolean;
  data_retention_enabled: boolean;
  theme: Theme;
  sms_disclaimer: string;
  external_notifications: {
    smtp_email_configured: boolean;
    twilio_sms_configured: boolean;
  };
}

export interface Indicator {
  type: string;
  name: string;
  weight: number;
  severity: string;
  description_en: string;
  description_te: string;
}

export interface ScanResult {
  scan_id?: number | null;
  scan_type: ScanType;
  input_summary: string;
  extracted_text?: string | null;
  risk_score: number;
  risk_level: RiskLevel;
  prediction_label: 'fraud' | 'suspicious' | 'legitimate' | 'uncertain';
  scam_category: string;
  scam_category_label_en: string;
  scam_category_label_te: string;
  model_confidence: number;
  model_name: string;
  is_uncertain: boolean;
  language: Language;
  explanation: string;
  explanation_en: string;
  explanation_te: string;
  recommendation: string;
  recommendation_en: string;
  recommendation_te: string;
  indicators: Indicator[];
  suspicious_keywords: string[];
  extracted_details: Record<string, any>;
  disclaimer: string;
  inference_ms: number;
  saved_to_history?: boolean;
  created_at: string;
}

export interface DashboardData {
  greeting_name: string;
  protection_status: string;
  total_scans: number;
  high_risk_alerts: number;
  medium_risk_alerts: number;
  low_risk_scans: number;
  reports_drafted: number;
  unread_notifications: number;
  recent_scans: Array<{
    id: number;
    scan_type: ScanType;
    input_summary: string;
    risk_score: number;
    risk_level: RiskLevel;
    scam_category: string;
    scam_category_label: string;
    reason: string;
    created_at: string;
  }>;
  safety_tips: Array<{
    title_en: string;
    title_te: string;
    body_en: string;
    body_te: string;
  }>;
  scam_categories_summary: Array<{
    category: string;
    label: string;
    count: number;
  }>;
}

export interface ScamGuide {
  id: string;
  severity: RiskLevel;
  title_en: string;
  title_te: string;
  what_en: string;
  what_te: string;
  warning_signs_en: string[];
  warning_signs_te: string[];
  example_en: string;
  example_te: string;
  identify_en: string;
  identify_te: string;
  action_en: string;
  action_te: string;
  never_share_en: string;
  never_share_te: string;
}

export interface IncidentReport {
  id: number;
  reference_code: string;
  scan_id?: number | null;
  category: string;
  description: string;
  incident_date?: string | null;
  channel: string;
  suspected_contact?: string | null;
  financial_loss_amount?: number | null;
  currency: string;
  status: 'draft' | 'saved' | 'ready_to_file';
  summary_en: string;
  summary_te: string;
  created_at: string;
  updated_at: string;
}

export interface TrustedContact {
  id: number;
  name: string;
  relationship_label: string;
  email?: string | null;
  phone?: string | null;
  consent_given: boolean;
  consent_at?: string | null;
  is_active: boolean;
  created_at: string;
}
