import React from 'react';
import { useApp } from '../context/AppContext';

interface Props {
  categoryId: string;
}

/**
 * Original, friendly, non-frightening 3-step picture-based scam education strip:
 * 1. How the scam begins
 * 2. How it tries to deceive you
 * 3. What you should do to stay safe
 *
 * Includes clear English and Telugu captions.
 */
const STORY_MAP: Record<
  string,
  {
    step1En: string;
    step1Te: string;
    step2En: string;
    step2Te: string;
    step3En: string;
    step3Te: string;
    accent: string;
  }
> = {
  digital_arrest: {
    step1En: 'A caller pretends to be Police, CBI, or Customs.',
    step1Te: 'పోలీసు లేదా CBI పేరుతో ఒక కాల్ వస్తుంది.',
    step2En: 'They scare you and ask to transfer money on video call.',
    step2Te: 'భయపెట్టి వీడియో కాల్‌లో డబ్బు పంపమని అడుగుతారు.',
    step3En: 'Cut the call. Tell your family. Call 1930.',
    step3Te: 'కాల్ కట్ చేయండి. కుటుంబానికి చెప్పండి. 1930 కి కాల్ చేయండి.',
    accent: '#DC2626',
  },
  fake_kyc: {
    step1En: 'You get an SMS: "Account blocked today!"',
    step1Te: '"ఖాతా ఈరోజు బ్లాక్ అవుతుంది!" అని SMS వస్తుంది.',
    step2En: 'A fake link asks for PAN, card, or OTP.',
    step2Te: 'నకిలీ లింక్‌ ద్వారా పాన్, కార్డు లేదా OTP అడుగుతారు.',
    step3En: 'Do not click. Check inside your real bank app or branch.',
    step3Te: 'లింక్ క్లిక్ చేయకండి. మీ బ్యాంక్ యాప్ లేదా బ్రాంచ్‌లో అడగండి.',
    accent: '#D97706',
  },
  fake_job: {
    step1En: 'A message promises easy money from home.',
    step1Te: 'ఇంటి నుండి సులభంగా డబ్బు వస్తుందని మెసేజ్ వస్తుంది.',
    step2En: 'They ask for a fee or deposit to unlock tasks.',
    step2Te: 'టాస్క్‌ల కోసం ముందుగా డబ్బు కట్టమని అడుగుతారు.',
    step3En: 'Real jobs never ask you to pay first. Ignore & block.',
    step3Te: 'నిజమైన ఉద్యోగాలు ముందు డబ్బు అడగవు. బ్లాక్ చేయండి.',
    accent: '#7C3AED',
  },
  otp_scam: {
    step1En: 'Someone says they sent a code to your phone by mistake.',
    step1Te: 'పొరపాటున మీ ఫోన్‌కు కోడ్ వచ్చిందని అడుగుతారు.',
    step2En: 'If you read the OTP, they can log in or take money.',
    step2Te: 'మీరు OTP చెబితే వారు మీ ఖాతా నుండి డబ్బు తీయగలరు.',
    step3En: 'Keep every OTP secret. Hang up right away.',
    step3Te: 'OTP ని ఎవరికీ చెప్పవద్దు. వెంటనే కాల్ ఆపండి.',
    accent: '#E11D48',
  },
  bank_impersonation: {
    step1En: 'A warning says your ATM card or password is locked.',
    step1Te: 'మీ కార్డు లేదా ఖాతా లాక్ అయిందని మెసేజ్ వస్తుంది.',
    step2En: 'It directs you to a lookalike website or helpline.',
    step2Te: 'నకిలీ వెబ్‌సైట్ లేదా నంబర్‌కు పంపిస్తారు.',
    step3En: 'Call only the number printed on the back of your card.',
    step3Te: 'మీ కార్డు వెనుక ఉన్న అధికారిక నంబర్‌కే కాల్ చేయండి.',
    accent: '#2563EB',
  },
  lottery_scam: {
    step1En: '"Congratulations! You won a huge prize or car!"',
    step1Te: '"మీరు పెద్ద బహుమతి గెలిచారు!" అని SMS వస్తుంది.',
    step2En: 'They ask for tax or delivery fee before sending it.',
    step2Te: 'బహుమతి కోసం ముందుగా పన్ను/ఫీజు అడుగుతారు.',
    step3En: 'If you have to pay to win, it is a scam. Delete it.',
    step3Te: 'డబ్బు కట్టి బహుమతి పొందడం మోసం. డిలీట్ చేయండి.',
    accent: '#CA8A04',
  },
  payment_scam: {
    step1En: 'A buyer sends a QR code saying "Scan to receive money."',
    step1Te: '"డబ్బు అందుకోవడానికి QR స్కాన్ చేయండి" అంటారు.',
    step2En: 'Entering your UPI PIN actually SENDS your money out.',
    step2Te: 'UPI PIN కొడితే మీ ఖాతా నుండి డబ్బు పోతుంది.',
    step3En: 'Remember: You NEVER need a PIN or QR to receive money.',
    step3Te: 'గుర్తుంచుకోండి: డబ్బు రావడానికి PIN ఎప్పుడూ అవసరం లేదు.',
    accent: '#059669',
  },
};

export const ScamIllustrations: React.FC<Props> = ({ categoryId }) => {
  const { language } = useApp();
  const s = STORY_MAP[categoryId] || STORY_MAP.fake_kyc;

  return (
    <div className="space-y-2">
      <div className="grid grid-cols-1 gap-3 md:grid-cols-3">
        {/* Panel 1: How it begins */}
        <div className="flex flex-col items-center rounded-2xl border border-slate-200 bg-sky-50/70 p-4 text-center dark:border-slate-700 dark:bg-navy-950/60">
          <svg viewBox="0 0 120 84" className="mb-2 h-20 w-28" aria-hidden="true">
            <rect x="34" y="8" width="52" height="68" rx="9" fill="#E0F2FE" stroke="#0284C7" strokeWidth="3" />
            <rect x="44" y="20" width="32" height="18" rx="4" fill="#0284C7" />
            <circle cx="52" cy="29" r="2.5" fill="#FFFFFF" />
            <circle cx="60" cy="29" r="2.5" fill="#FFFFFF" />
            <circle cx="68" cy="29" r="2.5" fill="#FFFFFF" />
            <line x1="44" y1="48" x2="76" y2="48" stroke="#64748B" strokeWidth="3" strokeLinecap="round" />
            <line x1="44" y1="57" x2="66" y2="57" stroke="#94A3B8" strokeWidth="3" strokeLinecap="round" />
            <circle cx="88" cy="18" r="10" fill={s.accent} />
            <text x="88" y="22" textAnchor="middle" fill="#FFFFFF" fontSize="13" fontWeight="bold">!</text>
          </svg>
          <span className="mb-1 rounded-full bg-sky-100 px-2.5 py-0.5 text-[11px] font-bold uppercase text-sky-800 dark:bg-sky-900/50 dark:text-sky-200">
            {language === 'te' ? '1. ఎలా మొదలవుతుంది' : '1. How it begins'}
          </span>
          <p className="text-xs leading-relaxed text-slate-700 dark:text-slate-300">
            {language === 'te' ? s.step1Te : s.step1En}
          </p>
        </div>

        {/* Panel 2: How it tries to deceive */}
        <div className="flex flex-col items-center rounded-2xl border border-amber-200 bg-amber-50/70 p-4 text-center dark:border-amber-900/50 dark:bg-amber-950/20">
          <svg viewBox="0 0 120 84" className="mb-2 h-20 w-28" aria-hidden="true">
            <circle cx="38" cy="40" r="20" fill="#FEF3C7" stroke="#D97706" strokeWidth="3" />
            <text x="38" y="45" textAnchor="middle" fill="#B45309" fontSize="18" fontWeight="bold">?</text>
            <path d="M62 40 L80 40" stroke="#D97706" strokeWidth="3.5" strokeLinecap="round" />
            <path d="M74 33 L82 40 L74 47" fill="none" stroke="#D97706" strokeWidth="3.5" strokeLinecap="round" strokeLinejoin="round" />
            <rect x="86" y="24" width="24" height="32" rx="5" fill="#FEE2E2" stroke="#DC2626" strokeWidth="2.5" />
            <text x="98" y="44" textAnchor="middle" fill="#DC2626" fontSize="14" fontWeight="bold">₹</text>
          </svg>
          <span className="mb-1 rounded-full bg-amber-100 px-2.5 py-0.5 text-[11px] font-bold uppercase text-amber-800 dark:bg-amber-900/50 dark:text-amber-200">
            {language === 'te' ? '2. ఎలా మోసం చేస్తారు' : '2. The trick'}
          </span>
          <p className="text-xs leading-relaxed text-slate-700 dark:text-slate-300">
            {language === 'te' ? s.step2Te : s.step2En}
          </p>
        </div>

        {/* Panel 3: Stay safe */}
        <div className="flex flex-col items-center rounded-2xl border border-emerald-200 bg-emerald-50/70 p-4 text-center dark:border-emerald-900/50 dark:bg-emerald-950/20">
          <svg viewBox="0 0 120 84" className="mb-2 h-20 w-28" aria-hidden="true">
            <path
              d="M60 10 L92 22 L92 44 C92 61 77 72 60 77 C43 72 28 61 28 44 L28 22 Z"
              fill="#DCFCE7"
              stroke="#16A34A"
              strokeWidth="3.5"
              strokeLinejoin="round"
            />
            <path
              d="M46 43 L56 53 L75 33"
              fill="none"
              stroke="#16A34A"
              strokeWidth="5"
              strokeLinecap="round"
              strokeLinejoin="round"
            />
          </svg>
          <span className="mb-1 rounded-full bg-emerald-100 px-2.5 py-0.5 text-[11px] font-bold uppercase text-emerald-800 dark:bg-emerald-900/50 dark:text-emerald-200">
            {language === 'te' ? '3. సురక్షితంగా ఉండండి' : '3. Stay safe'}
          </span>
          <p className="text-xs leading-relaxed text-slate-700 dark:text-slate-300">
            {language === 'te' ? s.step3Te : s.step3En}
          </p>
        </div>
      </div>

      <p className="text-[11px] text-slate-500 dark:text-slate-400">
        {language === 'te'
          ? 'గమనిక: ఇది సాధారణ ఉదాహరణ మాత్రమే — ప్రతి మోసం ఒకే విధంగా జరగకపోవచ్చు.'
          : 'Illustration note: Real scams can vary; not every scam follows the exact same pattern.'}
      </p>
    </div>
  );
};
