"""Builds the gorgeous, easy-to-understand CyberShield AI Student Guide PDF via headless Chrome."""

from __future__ import annotations

import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
SHOTS = DOCS / "screenshots"
ASSETS = DOCS / "guide_assets"

HTML_OUT = DOCS / "CyberShield_AI_Student_Guide.html"
PDF_OUT = DOCS / "CyberShield_AI_Student_Guide.pdf"


def uri(p: Path) -> str:
    return p.resolve().as_uri()


def build_html() -> str:
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<title>CyberShield AI — Complete Student Understanding & Viva Guide</title>
<style>
  @page {{
    size: A4;
    margin: 14mm 14mm 16mm 14mm;
    @bottom-left {{
      content: "CyberShield AI  •  Student Understanding & Viva Guide";
      font-family: 'Segoe UI', 'Nirmala UI', sans-serif;
      font-size: 7.5pt;
      color: #64748B;
    }}
    @bottom-right {{
      content: "Page " counter(page) " of " counter(pages);
      font-family: 'Segoe UI', sans-serif;
      font-size: 7.5pt;
      color: #64748B;
    }}
  }}
  @page :first {{
    margin: 0;
    @bottom-left {{ content: none; }}
    @bottom-right {{ content: none; }}
  }}

  * {{ box-sizing: border-box; }}
  body {{
    margin: 0;
    font-family: 'Segoe UI', 'Nirmala UI', Arial, sans-serif;
    font-size: 9.4pt;
    line-height: 1.5;
    color: #1E293B;
    background: #FFFFFF;
  }}

  /* Cover Page */
  .cover {{
    width: 210mm;
    height: 297mm;
    background: linear-gradient(155deg, #060D21 0%, #0F234B 52%, #0B3A5E 100%);
    color: #FFFFFF;
    padding: 26mm 22mm 20mm 22mm;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    page-break-after: always;
    position: relative;
    overflow: hidden;
  }}
  .cover-badge {{
    display: inline-block;
    background: rgba(6, 182, 212, 0.2);
    border: 1px solid rgba(34, 211, 238, 0.5);
    color: #67E8F9;
    font-size: 8.5pt;
    font-weight: 700;
    letter-spacing: 1.4px;
    text-transform: uppercase;
    padding: 5px 14px;
    border-radius: 999px;
    margin-bottom: 18px;
  }}
  .cover h1 {{
    font-size: 40pt;
    line-height: 1.08;
    margin: 0 0 12px 0;
    font-weight: 800;
    letter-spacing: -0.5px;
  }}
  .cover h1 span {{ color: #38BDF8; }}
  .cover-sub {{
    font-size: 14pt;
    color: #CBD5E1;
    font-weight: 400;
    max-width: 90%;
    margin: 0 0 28px 0;
    line-height: 1.45;
  }}
  .cover-pills {{
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
    margin-top: 10px;
  }}
  .pill {{
    background: rgba(255,255,255,0.09);
    border: 1px solid rgba(255,255,255,0.18);
    border-radius: 8px;
    padding: 6px 11px;
    font-size: 8.2pt;
    color: #E2E8F0;
    font-weight: 600;
  }}
  .cover-highlights {{
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 12px;
    margin: 26px 0;
  }}
  .cover-stat {{
    background: rgba(255,255,255,0.07);
    border: 1px solid rgba(56,189,248,0.28);
    border-radius: 12px;
    padding: 14px;
  }}
  .cover-stat .big {{ font-size: 20pt; font-weight: 800; color: #38BDF8; display: block; }}
  .cover-stat .lbl {{ font-size: 8pt; color: #CBD5E1; }}
  .cover-footer {{
    border-top: 1px solid rgba(255,255,255,0.16);
    padding-top: 14px;
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 12px;
    font-size: 8.8pt;
    color: #CBD5E1;
  }}
  .cover-footer strong {{ color: #FFFFFF; display: block; font-size: 9.2pt; }}

  /* Headings & sections */
  .chapter-tag {{
    display: inline-block;
    background: #EFF6FF;
    color: #1D4ED8;
    font-size: 7.5pt;
    font-weight: 800;
    letter-spacing: 1px;
    text-transform: uppercase;
    padding: 3px 9px;
    border-radius: 5px;
    margin-bottom: 5px;
  }}
  h2 {{
    font-size: 15.5pt;
    font-weight: 800;
    color: #0F172A;
    margin: 2px 0 8px 0;
    padding-bottom: 5px;
    border-bottom: 2.5px solid #2563EB;
  }}
  h3 {{
    font-size: 10.5pt;
    font-weight: 700;
    color: #1E3A8A;
    margin: 10px 0 4px 0;
  }}
  p {{ margin: 0 0 7px 0; }}
  ul, ol {{ margin: 4px 0 9px 18px; padding: 0; }}
  li {{ margin-bottom: 3.5px; }}
  .page-break {{ page-break-before: always; }}
  .avoid-break {{ break-inside: avoid; page-break-inside: avoid; }}

  /* Callout Boxes */
  .box {{
    border-radius: 9px;
    padding: 10px 13px;
    margin: 10px 0;
    break-inside: avoid;
    font-size: 8.9pt;
  }}
  .box-analogy {{
    background: #F0F9FF;
    border-left: 4px solid #0284C7;
  }}
  .box-viva {{
    background: #ECFDF5;
    border-left: 4px solid #059669;
  }}
  .box-warn {{
    background: #FEF3C7;
    border-left: 4px solid #D97706;
  }}
  .box-danger {{
    background: #FEF2F2;
    border-left: 4px solid #DC2626;
  }}
  .box-title {{
    font-weight: 800;
    font-size: 8.2pt;
    text-transform: uppercase;
    letter-spacing: 0.6px;
    margin-bottom: 3px;
    display: block;
  }}
  .box-analogy .box-title {{ color: #0369A1; }}
  .box-viva .box-title {{ color: #047857; }}
  .box-warn .box-title {{ color: #B45309; }}
  .box-danger .box-title {{ color: #B91C1C; }}

  /* Tables */
  table {{
    width: 100%;
    border-collapse: collapse;
    margin: 8px 0 11px 0;
    font-size: 8.1pt;
    break-inside: avoid;
  }}
  th {{
    background: #0F172A;
    color: #FFFFFF;
    text-align: left;
    padding: 6px 7px;
    font-weight: 700;
  }}
  td {{
    border-bottom: 1px solid #E2E8F0;
    padding: 5.5px 7px;
    vertical-align: top;
  }}
  tr:nth-child(even) td {{ background: #F8FAFC; }}
  tr.highlight td {{ background: #DBEAFE !important; font-weight: 700; color: #0F172A; }}

  /* Code blocks */
  pre {{
    background: #0F172A;
    color: #E2E8F0;
    padding: 9px 12px;
    border-radius: 8px;
    font-family: Consolas, 'Courier New', monospace;
    font-size: 7.7pt;
    line-height: 1.45;
    overflow-x: hidden;
    white-space: pre-wrap;
    margin: 6px 0 10px 0;
    break-inside: avoid;
  }}
  code {{
    background: #F1F5F9;
    color: #0F172A;
    padding: 1px 4px;
    border-radius: 4px;
    font-family: Consolas, 'Courier New', monospace;
    font-size: 8.2pt;
  }}

  /* Grids & Cards */
  .grid-2 {{ display: grid; grid-template-columns: 1fr 1fr; gap: 11px; margin: 8px 0; }}
  .grid-4 {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 8px; margin: 8px 0; }}
  .card {{
    border: 1px solid #CBD5E1;
    border-radius: 9px;
    padding: 9px 11px;
    background: #FFFFFF;
    break-inside: avoid;
  }}
  .card h4 {{ margin: 0 0 4px 0; font-size: 9pt; color: #0F172A; }}
  .card p {{ font-size: 8.1pt; color: #475569; margin: 0; }}

  /* Screenshot frames */
  .shot-grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 10px; margin: 8px 0; }}
  .shot {{
    border: 1px solid #CBD5E1;
    border-radius: 8px;
    overflow: hidden;
    background: #F8FAFC;
    break-inside: avoid;
  }}
  .shot img {{ width: 100%; display: block; border-bottom: 1px solid #E2E8F0; }}
  .shot .cap {{ padding: 5px 8px; font-size: 7.8pt; color: #334155; }}
  .shot .cap strong {{ color: #0F172A; }}
  .chart-wrap {{
    border: 1px solid #E2E8F0;
    border-radius: 8px;
    padding: 6px;
    background: #FFFFFF;
    margin: 8px 0;
    break-inside: avoid;
  }}
  .chart-wrap img {{ width: 100%; display: block; }}

  /* TOC */
  .toc-item {{
    display: flex;
    justify-content: space-between;
    padding: 3.5px 0;
    border-bottom: 1px dotted #CBD5E1;
    font-size: 8.8pt;
  }}
  .toc-item strong {{ color: #0F172A; }}
  .toc-item span {{ color: #2563EB; font-weight: 700; }}

  /* Q&A */
  .qa {{
    border: 1px solid #E2E8F0;
    border-left: 3.5px solid #2563EB;
    border-radius: 7px;
    padding: 7px 10px;
    margin-bottom: 7px;
    background: #FFFFFF;
    break-inside: avoid;
  }}
  .qa .q {{ font-weight: 700; color: #0F172A; font-size: 8.6pt; margin-bottom: 2px; }}
  .qa .a {{ color: #334155; font-size: 8.2pt; margin: 0; }}

  /* Badge helpers */
  .badge-low {{ background: #DCFCE7; color: #166534; padding: 2px 7px; border-radius: 99px; font-size: 7.3pt; font-weight: 800; }}
  .badge-med {{ background: #FEF3C7; color: #92400E; padding: 2px 7px; border-radius: 99px; font-size: 7.3pt; font-weight: 800; }}
  .badge-high {{ background: #FEE2E2; color: #991B1B; padding: 2px 7px; border-radius: 99px; font-size: 7.3pt; font-weight: 800; }}
  .telugu {{ font-family: 'Nirmala UI', 'Segoe UI', sans-serif; }}
</style>
</head>
<body>

<!-- ================= COVER PAGE ================= -->
<div class="cover">
  <div>
    <div class="cover-badge">Complete Student Understanding &amp; Viva Guide</div>
    <h1>Cyber<span>Shield</span> AI</h1>
    <p class="cover-sub">
      AI-Powered Intelligent Cyber Fraud Detection, Risk Assessment &amp; Prevention Platform —
      explained in plain, simple English so you truly understand how every line, model, screen, and security feature works.
    </p>
    <div class="cover-pills">
      <div class="pill">React + TypeScript</div>
      <div class="pill">Python FastAPI</div>
      <div class="pill">PostgreSQL</div>
      <div class="pill">Scikit-learn ML</div>
      <div class="pill">OCR + UPI QR</div>
      <div class="pill telugu">🇺🇸 English &amp; 🇮🇳 తెలుగు</div>
      <div class="pill">Simple &amp; Advanced Modes</div>
      <div class="pill">Telugu Voice Read-Aloud</div>
    </div>

    <div class="cover-highlights">
      <div class="cover-stat">
        <span class="big">16</span>
        <span class="lbl">Complete Working Modules</span>
      </div>
      <div class="cover-stat">
        <span class="big">273K+</span>
        <span class="lbl">Real URL &amp; SMS Samples Benchmarked</span>
      </div>
      <div class="cover-stat">
        <span class="big">99.75%</span>
        <span class="lbl">Phishing URL Accuracy (201K PhiUSIIL)</span>
      </div>
    </div>
  </div>

  <div>
    <div style="background: rgba(239,68,68,0.16); border: 1px solid rgba(248,113,113,0.45); border-radius: 10px; padding: 11px 14px; font-size: 8.4pt; margin-bottom: 18px; color: #FECACA;">
      <strong style="color:#FFFFFF;">Important Academic &amp; Safety Note:</strong>
      AI predictions are probabilistic and help users make safer decisions — they cannot guarantee detection of 100% of scams.
      This app prepares incident drafts only and does not submit police complaints. For real cybercrime in India:
      call <strong style="color:#FFFFFF;">1930</strong> or visit <strong style="color:#FFFFFF;">https://cybercrime.gov.in/</strong>.
    </div>

    <div class="cover-footer">
      <div>
        <strong>Student Author</strong>
        Vadlamudi Tejaswini (23NE1A05P1)<br/>
        Dept. of Computer Science &amp; Engineering<br/>
        Tirumala Engineering College
      </div>
      <div>
        <strong>Project Guide &amp; Year</strong>
        P. Naga Priyanka<br/>
        Academic Year: 2026–2027<br/>
        Base Paper: Chipa et al., IJACSA Vol. 13, No. 10 (2022)
      </div>
    </div>
  </div>
</div>

<!-- ================= TABLE OF CONTENTS ================= -->
<div class="chapter-tag">Roadmap</div>
<h2>What You Will Learn in This Guide</h2>
<p>This guide is written so that <strong>even if you have never built an AI web app before</strong>, you can read it in 20 minutes and explain every single part of CyberShield AI confidently to your project guide or external examiner.</p>

<div style="margin: 12px 0 18px 0;">
  <div class="toc-item"><strong>1. What Is CyberShield AI? (In Simple Words)</strong><span>Problem &amp; Goal</span></div>
  <div class="toc-item"><strong>2. Base Paper &amp; Research Gap</strong><span>IJACSA 2022 SLR</span></div>
  <div class="toc-item"><strong>3. How the Whole System Works</strong><span>Visual Architecture</span></div>
  <div class="toc-item"><strong>4. Folder Structure Explained</strong><span>Where Every File Lives</span></div>
  <div class="toc-item"><strong>5. All 16 Features &amp; Real App Screenshots</strong><span>Complete Tour</span></div>
  <div class="toc-item"><strong>6. Machine Learning Made Easy (+ Real Charts!)</strong><span>SMS, URL, XAI &amp; Metrics</span></div>
  <div class="toc-item"><strong>7. Security, Privacy &amp; Honest Limitations</strong><span>What Examiners Love</span></div>
  <div class="toc-item"><strong>8. How to Run &amp; Test on Your Laptop</strong><span>Copy-Paste Commands</span></div>
  <div class="toc-item"><strong>9. How to Deploy Live to the Internet</strong><span>GitHub, Supabase, Render, Vercel</span></div>
  <div class="toc-item"><strong>10. 5-Minute Live Demo Script + Top 20 Viva Q&amp;A</strong><span>Viva Ready!</span></div>
</div>

<div class="box box-analogy">
  <span class="box-title">How to Read This Guide Best</span>
  Don't memorize code line by line! Instead, focus on the <strong>"why"</strong> behind each box:
  <em>Why did we use this model? Why don't we open submitted URLs? Why is Risk Score different from Model Confidence?</em>
  Answering the "why" clearly is what impresses final-year evaluators.
</div>

<!-- ================= CHAPTER 1 ================= -->
<div class="chapter-tag" style="margin-top: 16px;">Chapter 1</div>
<h2>What Is CyberShield AI? (In Simple Words)</h2>

<div class="box box-analogy">
  <span class="box-title">Simple Analogy</span>
  Imagine your phone receives a scary SMS: <em>"CBI Police: You are under digital arrest!"</em> or a link like
  <code>sbi-kyc-update.xyz</code>. Before you click, reply, or pay, <strong>CyberShield AI acts like a smart digital security guard</strong>.
  You show it the message, link, screenshot, or UPI QR code — and it quickly tells you:
  <strong>(1) How risky is it?</strong> &nbsp; <strong>(2) Why does it look suspicious?</strong> (in English or Telugu) &nbsp;
  <strong>(3) What safe step should you take next?</strong>
</div>

<h3>The 8 Everyday Cyber Frauds We Protect Against</h3>
<div class="grid-4">
  <div class="card"><h4>1. Suspicious SMS</h4><p>Fake bank alerts, spam links, urgent threats.</p></div>
  <div class="card"><h4>2. Phishing URLs</h4><p>Fake websites copying SBI, HDFC, Amazon, etc.</p></div>
  <div class="card"><h4>3. Digital Arrest</h4><p>Scammers acting as Police, CBI, ED, or Customs.</p></div>
  <div class="card"><h4>4. Fake KYC Update</h4><p>"Account blocked tonight! Update PAN now."</p></div>
  <div class="card"><h4>5. Fake Job Offers</h4><p>"Earn ₹5,000/day liking YouTube videos."</p></div>
  <div class="card"><h4>6. Payment Requests</h4><p>Fake refunds, loan fees, or advance traps.</p></div>
  <div class="card"><h4>7. UPI QR Codes</h4><p>"Scan QR &amp; enter PIN to receive money."</p></div>
  <div class="card"><h4>8. Screenshots</h4><p>Scam chats/images read automatically with OCR.</p></div>
</div>

<div class="avoid-break">
<h3>What Every Scan Gives the User</h3>
<div class="grid-4">
  <div class="card" style="border-top:3px solid #16A34A;"><span class="badge-low">LOW: 0–29</span><p style="margin-top:5px;">No strong fraud signals found. Stay alert anyway.</p></div>
  <div class="card" style="border-top:3px solid #D97706;"><span class="badge-med">MEDIUM: 30–69</span><p style="margin-top:5px;">Suspicious patterns. Verify officially before acting.</p></div>
  <div class="card" style="border-top:3px solid #DC2626;"><span class="badge-high">HIGH: 70–100</span><p style="margin-top:5px;">Strong fraud threat. Do NOT click, pay, or share OTP.</p></div>
  <div class="card" style="border-top:3px solid #0284C7;"><strong>EN &amp; <span class="telugu">తెలుగు</span></strong><p style="margin-top:5px;">Clear reasons &amp; next steps in both languages.</p></div>
</div>
</div>

<!-- ================= CHAPTER 2 ================= -->
<div class="page-break"></div>
<div class="chapter-tag">Chapter 2</div>
<h2>Base Paper &amp; Research Gap</h2>
<p>Every strong final-year project connects directly to a published research paper. Our base paper is:</p>
<div class="box box-viva">
  <span class="box-title">Base Paper Reference</span>
  <strong>Irma Huamanñahui Chipa, Javier Gamboa-Cruzado &amp; Jimmy Ramirez Villacorta (2022)</strong>,<br/>
  <em>"Mobile Applications for Cybercrime Prevention: A Comprehensive Systematic Review"</em>,<br/>
  International Journal of Advanced Computer Science and Applications (<strong>IJACSA</strong>), Vol. 13, No. 10, pp. 73–82.
</div>

<p>The authors searched 7 major research databases (Web of Science, Scopus, ScienceDirect, ACM, ProQuest, Wiley, Taylor &amp; Francis) and carefully reviewed <strong>68 peer-reviewed papers (2017–2022)</strong> using the Kitchenham &amp; Charters Systematic Literature Review method.</p>

<div class="chart-wrap">
  <img src="{uri(ASSETS / 'chart_base_paper.png')}" alt="Base Paper Findings Chart" />
</div>

<table>
  <tr>
    <th style="width:28%;">What the Base Paper Did</th>
    <th style="width:32%;">The Research Gap (What Was Missing)</th>
    <th style="width:40%;">How CyberShield AI Solves It</th>
  </tr>
  <tr>
    <td>Surveyed 68 papers and found <strong>Machine Learning (26.4%)</strong> is the most used detection technique.</td>
    <td>It is only a literature review — it does <strong>not build or test a working application</strong>.</td>
    <td>We built a complete, tested, working full-stack platform with real trained ML models.</td>
  </tr>
  <tr>
    <td>Listed <strong>Malware (14.2%)</strong> &amp; <strong>Phishing (11.3%)</strong> as top cybercrimes.</td>
    <td>Does not combine <strong>multiple scam types</strong> (SMS, URL, screenshots, UPI QR) in one tool.</td>
    <td>Unified backend handling SMS, URL, OCR Screenshot, and UPI QR scanning in one dashboard.</td>
  </tr>
  <tr>
    <td>Discussed technical detection methods for researchers.</td>
    <td>No <strong>Explainable AI</strong>, no <strong>Telugu/regional language support</strong>, and no <strong>victim reporting guidance</strong>.</td>
    <td>Explains <em>why</em> something is risky in English &amp; Telugu, plus <strong>1930 / cybercrime.gov.in</strong> report drafting.</td>
  </tr>
</table>

<!-- ================= CHAPTER 3 ================= -->
<div class="page-break"></div>
<div class="chapter-tag">Chapter 3</div>
<h2>How the Whole System Works (Architecture)</h2>
<p>Think of CyberShield AI like a restaurant: the <strong>React Frontend</strong> is the dining table the user sees, the <strong>FastAPI Backend</strong> is the kitchen that validates and processes requests, the <strong>ML Models / OCR / QR</strong> are the specialist chefs, and <strong>PostgreSQL</strong> is the record book.</p>

<!-- Crisp Vector SVG Architecture Diagram -->
<div class="avoid-break" style="border: 1px solid #CBD5E1; border-radius: 10px; padding: 12px; background: #F8FAFC; margin: 10px 0;">
  <svg viewBox="0 0 820 310" width="100%" xmlns="http://www.w3.org/2000/svg" style="font-family: 'Segoe UI', sans-serif;">
    <defs>
      <marker id="arr" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
        <path d="M 0 0 L 10 5 L 0 10 z" fill="#2563EB"/>
      </marker>
    </defs>

    <!-- Row 1: Inputs -->
    <rect x="20" y="12" width="175" height="44" rx="8" fill="#1E293B"/>
    <text x="107" y="39" fill="#FFFFFF" font-size="12" font-weight="700" text-anchor="middle">1. SMS Message</text>

    <rect x="220" y="12" width="175" height="44" rx="8" fill="#1E293B"/>
    <text x="307" y="39" fill="#FFFFFF" font-size="12" font-weight="700" text-anchor="middle">2. Website URL</text>

    <rect x="420" y="12" width="175" height="44" rx="8" fill="#1E293B"/>
    <text x="507" y="39" fill="#FFFFFF" font-size="12" font-weight="700" text-anchor="middle">3. Screenshot (PNG/JPG)</text>

    <rect x="620" y="12" width="175" height="44" rx="8" fill="#1E293B"/>
    <text x="707" y="39" fill="#FFFFFF" font-size="12" font-weight="700" text-anchor="middle">4. UPI QR Code Image</text>

    <!-- Arrows down -->
    <line x1="107" y1="56" x2="290" y2="82" stroke="#2563EB" stroke-width="2" marker-end="url(#arr)"/>
    <line x1="307" y1="56" x2="360" y2="82" stroke="#2563EB" stroke-width="2" marker-end="url(#arr)"/>
    <line x1="507" y1="56" x2="460" y2="82" stroke="#2563EB" stroke-width="2" marker-end="url(#arr)"/>
    <line x1="707" y1="56" x2="530" y2="82" stroke="#2563EB" stroke-width="2" marker-end="url(#arr)"/>

    <!-- Row 2: Frontend -->
    <rect x="90" y="84" width="640" height="42" rx="9" fill="#2563EB"/>
    <text x="410" y="109" fill="#FFFFFF" font-size="12.5" font-weight="700" text-anchor="middle">React + TypeScript + Tailwind Frontend  (English &amp; Telugu • Dark &amp; Light • JWT Token)</text>

    <line x1="410" y1="126" x2="410" y2="149" stroke="#2563EB" stroke-width="2" marker-end="url(#arr)"/>

    <!-- Row 3: FastAPI -->
    <rect x="90" y="151" width="640" height="40" rx="9" fill="#0F172A"/>
    <text x="410" y="175" fill="#38BDF8" font-size="12" font-weight="700" text-anchor="middle">Python FastAPI Backend  (Validation • Bcrypt/JWT • Rate Limit • RBAC • Security Headers)</text>

    <!-- Arrows to 3 processing engines -->
    <line x1="250" y1="191" x2="155" y2="213" stroke="#2563EB" stroke-width="2" marker-end="url(#arr)"/>
    <line x1="410" y1="191" x2="410" y2="213" stroke="#2563EB" stroke-width="2" marker-end="url(#arr)"/>
    <line x1="570" y1="191" x2="665" y2="213" stroke="#2563EB" stroke-width="2" marker-end="url(#arr)"/>

    <!-- Row 4: AI / Extraction -->
    <rect x="20" y="215" width="250" height="42" rx="8" fill="#0284C7"/>
    <text x="145" y="233" fill="#FFFFFF" font-size="10.8" font-weight="700" text-anchor="middle">SMS Fraud Model + Scam Patterns</text>
    <text x="145" y="248" fill="#E0F2FE" font-size="9.5" text-anchor="middle">TF-IDF + Logistic Regression</text>

    <rect x="285" y="215" width="250" height="42" rx="8" fill="#4F46E5"/>
    <text x="410" y="233" fill="#FFFFFF" font-size="10.8" font-weight="700" text-anchor="middle">Phishing URL Model (SSRF-Safe)</text>
    <text x="410" y="248" fill="#E0E7FF" font-size="9.5" text-anchor="middle">28 Lexical Features • 201K PhiUSIIL</text>

    <rect x="550" y="215" width="250" height="42" rx="8" fill="#059669"/>
    <text x="675" y="233" fill="#FFFFFF" font-size="10.8" font-weight="700" text-anchor="middle">Media Scanners (In-Memory)</text>
    <text x="675" y="248" fill="#D1FAE5" font-size="9.5" text-anchor="middle">RapidOCR + OpenCV QR Decoder</text>

    <!-- Arrows to output row -->
    <line x1="145" y1="257" x2="145" y2="271" stroke="#2563EB" stroke-width="2" marker-end="url(#arr)"/>
    <line x1="410" y1="257" x2="410" y2="271" stroke="#2563EB" stroke-width="2" marker-end="url(#arr)"/>
    <line x1="675" y1="257" x2="675" y2="271" stroke="#2563EB" stroke-width="2" marker-end="url(#arr)"/>

    <!-- Row 5: Output & DB -->
    <rect x="20" y="273" width="250" height="30" rx="6" fill="#FEE2E2" stroke="#DC2626"/>
    <text x="145" y="292" fill="#991B1B" font-size="10" font-weight="700" text-anchor="middle">Risk Score + XAI Reasons (EN / TE)</text>

    <rect x="285" y="273" width="250" height="30" rx="6" fill="#DBEAFE" stroke="#2563EB"/>
    <text x="410" y="292" fill="#1E3A8A" font-size="10" font-weight="700" text-anchor="middle">PostgreSQL (11 Normalized Tables)</text>

    <rect x="550" y="273" width="250" height="30" rx="6" fill="#FEF3C7" stroke="#D97706"/>
    <text x="675" y="292" fill="#92400E" font-size="10" font-weight="700" text-anchor="middle">1930 Report Draft &amp; Family Alert</text>
  </svg>
</div>

<h3>Follow One SMS Scan — Step by Step</h3>
<ol>
  <li><strong>User pastes an SMS</strong> in the React page and clicks <strong>Analyze Now</strong>.</li>
  <li><strong>Axios sends</strong> <code>POST /api/scan/sms</code> with the user's JWT Bearer token in the header.</li>
  <li><strong>FastAPI checks</strong> who the user is, checks the rate limit, and calls <code>RiskAssessmentEngine.assess_sms()</code>.</li>
  <li><strong>The engine</strong> cleans the text (masking raw phone/OTP digits), runs the trained <strong>TF-IDF + Logistic Regression</strong> model, checks 7 Indian scam patterns, and scans any embedded URLs.</li>
  <li><strong>OTP redaction</strong> scrubs sensitive digits before saving to PostgreSQL (<code>scan_records</code> + <code>detection_results</code>).</li>
  <li><strong>A JSON response</strong> returns the risk score, risk level, separate model confidence, exact suspicious word weights, and bilingual English + Telugu explanation and safety steps.</li>
</ol>

<!-- ================= CHAPTER 4 ================= -->
<div class="page-break"></div>
<div class="chapter-tag">Chapter 4</div>
<h2>Folder Structure Explained (Where Everything Lives)</h2>
<p>When you open <code>cybershield-ai/</code> in VS Code, here is what each folder does — no guessing needed:</p>

<table>
  <tr><th style="width:26%;">Folder / File</th><th>What Lives Inside (Plain English)</th></tr>
  <tr><td><code>frontend/src/pages/</code></td><td>Every screen the user sees: Login, Register, Dashboard, SMS/URL/Image/QR Scanners, Guides, Scammed, History, Reports, Settings, Admin, Verify Email, Reset Password.</td></tr>
  <tr><td><code>frontend/src/components/</code></td><td>Reusable UI blocks: <code>Layout.tsx</code> (sidebar, top bar, bell), <code>ScanResultCard.tsx</code>, <code>RiskBadge.tsx</code>, <code>ProtectedRoute.tsx</code>.</td></tr>
  <tr><td><code>frontend/src/i18n/</code></td><td><code>translations.ts</code> — Complete English &amp; Telugu dictionary for the entire UI.</td></tr>
  <tr><td><code>frontend/src/context/</code></td><td><code>AppContext.tsx</code> — Remembers logged-in user, language (EN/TE), and theme (Dark/Light).</td></tr>
  <tr><td><code>backend/app/api/</code></td><td>REST API routes: <code>auth.py</code>, <code>scans.py</code>, <code>reports.py</code>, <code>settings_api.py</code>, <code>admin.py</code>, <code>deps.py</code>.</td></tr>
  <tr><td><code>backend/app/services/</code></td><td>Smart logic: <code>risk_engine.py</code> (ML + XAI), <code>media_scanner.py</code> (OCR + QR), <code>threat_intel.py</code> (optional Safe Browsing/VirusTotal), <code>scam_content.py</code> (7 EN/TE guides).</td></tr>
  <tr><td><code>backend/app/models/</code></td><td><code>entities.py</code> — The 11 normalized SQLAlchemy database tables (PostgreSQL-compatible).</td></tr>
  <tr><td><code>backend/alembic/</code></td><td>Database migration setup + <code>0001_initial_schema.py</code> (version-controlled table creation).</td></tr>
  <tr><td><code>ml/</code></td><td><code>feature_extractors.py</code> (shared between training &amp; API so zero skew!), <code>indian_scam_corpus.py</code>, <code>train_models.py</code>, <code>large_scale_benchmark.py</code>.</td></tr>
  <tr><td><code>trained_models/</code></td><td>Saved <code>.joblib</code> ML brains + <code>evaluation_report.json</code> + <code>large_scale_benchmark.json</code>.</td></tr>
  <tr><td><code>database/schema.sql</code></td><td>Ready-to-import PostgreSQL SQL DDL for Supabase or any PostgreSQL database.</td></tr>
  <tr><td><code>tests/</code></td><td><code>tests/backend/test_api.py</code> (API/OCR/QR/RBAC tests) &amp; <code>tests/ml/test_models.py</code> (ML unit tests).</td></tr>
  <tr><td><code>docs/</code></td><td>Project documentation, ML evaluation reports, real screenshots, and this Student Guide PDF!</td></tr>
  <tr><td><code>deployment/ &amp; docker-compose.yml</code></td><td>Cloud deployment blueprints for Render (<code>render.yaml</code>), Vercel (<code>frontend/vercel.json</code>), and Docker.</td></tr>
</table>

<div class="box box-warn">
  <span class="box-title">Never Commit These Files to GitHub!</span>
  <code>.env</code> (contains secret keys &amp; passwords), <code>*.db</code> (local SQLite DB), <code>node_modules/</code>, and the 56 MB raw CSVs (<code>phiusiil_urls.csv</code>, <code>smishing_combined.csv</code>). They are already blocked automatically by <code>.gitignore</code>.
</div>

<!-- ================= CHAPTER 5 ================= -->
<div class="chapter-tag" style="margin-top: 12px;">Chapter 5</div>
<h2>All 16 Features &amp; Real App Screenshots</h2>
<p>Every screenshot below was captured from the <strong>actual running CyberShield AI web app</strong> (not a mockup or design image).</p>

<div class="shot-grid">
  <div class="shot">
    <img src="{uri(SHOTS / '01_login.png')}" alt="Login Screen" />
    <div class="cap"><strong>1. Accessible Login &amp; Auth:</strong> Airy light-blue design, <strong>🇺🇸 English | 🇮🇳 తెలుగు</strong> switch, password show/hide toggle, Forgot/Reset/Verify pages, and direct <strong>CALL 1930</strong> button (no login needed!).</div>
  </div>
  <div class="shot">
    <img src="{uri(SHOTS / '02_dashboard.png')}" alt="User Dashboard" />
    <div class="cap"><strong>2. Home Dashboard + ONE BIG CHECK Button:</strong> Unified smart scanner (SMS/URL/Screenshot/QR auto-detect), <strong>CALL 1930</strong> &amp; <strong>CALL FAMILY</strong> buttons, live DB KPI counts, and quick actions.</div>
  </div>
  <div class="shot">
    <img src="{uri(SHOTS / '03_sms_scan_en.png')}" alt="SMS Scan Simple/Traffic-Light" />
    <div class="cap"><strong>3. Traffic-Light Fraud Result (Simple Mode Default):</strong> High-contrast Red/Yellow/Green alert, <strong>STOP! Don't pay. Don't share OTP.</strong>, big <strong>Listen</strong> button, and <strong>CALL 1930 / CALL FAMILY</strong>.</div>
  </div>
  <div class="shot">
    <img src="{uri(SHOTS / '04_sms_scan_te.png')}" alt="SMS Scan Telugu Unicode" />
    <div class="cap"><strong>4. Full Telugu Mode (<span class="telugu">తెలుగు</span>) + TTS:</strong> One click switches UI, warnings (<span class="telugu">ఆగండి! డబ్బు పంపవద్దు.</span>), and browser Telugu voice read-aloud (<span class="telugu">వినండి / ఆపండి</span>).</div>
  </div>
</div>

<div class="page-break"></div>
<div class="shot-grid">
  <div class="shot">
    <img src="{uri(SHOTS / '05_url_scan.png')}" alt="Phishing URL Scan" />
    <div class="cap"><strong>5. Phishing URL Scan (SSRF-Safe):</strong> <code>https://sbi-kyc-update.xyz/login/verify</code> flagged <strong>HIGH (100/100)</strong> even with HTTPS — URL is never visited!</div>
  </div>
  <div class="shot">
    <img src="{uri(SHOTS / '06_notifications.png')}" alt="Notifications Bell" />
    <div class="cap"><strong>6. In-App Notifications &amp; Family Alerts:</strong> Live unread badge, alert list, mark-as-read, plus consent-gated trusted contact alerts.</div>
  </div>
  <div class="shot">
    <img src="{uri(SHOTS / '07_settings.png')}" alt="Settings Screen" />
    <div class="cap"><strong>7. Settings (PDF p.6 layout):</strong> Profile, Telugu/English, SMS preference (with browser disclaimer), Alerts, Family Alert, Privacy, Dark/Light, Help (1930), Logout, Delete Account.</div>
  </div>
  <div class="shot">
    <img src="{uri(SHOTS / '08_admin_overview.png')}" alt="Admin Overview" />
    <div class="cap"><strong>8. Admin Analytics Dashboard:</strong> Backend RBAC-protected KPIs, 14-day stacked charts, category breakdown, user &amp; report status management, audit logs.</div>
  </div>
</div>

<div class="shot" style="margin: 10px 0;">
  <img src="{uri(SHOTS / '09_admin_models.png')}" alt="Admin ML Model Performance" />
  <div class="cap"><strong>9. Admin ML Model Performance Tab (Synced with Live Artifacts!):</strong> Displays exact metadata read directly from the loaded <code>.joblib</code> models — SMS <code>TF-IDF + LogisticRegression v1.0.0</code> (5,268 msgs) &amp; URL <code>LogisticRegression v2.0.0-large</code> (<strong>201,040</strong> balanced PhiUSIIL URLs).</div>
</div>

<h3>Accessibility-First Upgrades &amp; Project Scope Audit (vs. Proposal)</h3>
<table>
  <tr><th style="width:28%;">Module / Component</th><th style="width:18%;">Status</th><th>Details</th></tr>
  <tr><td><strong>React Web Application</strong></td><td><span class="badge-low">IMPLEMENTED</span></td><td>Simple (default) &amp; Advanced modes, Traffic-Light results, Telugu TTS Listen/Stop, ONE BIG CHECK Button (<code>/api/scan/smart</code>), CALL 1930 &amp; CALL FAMILY, Picture-Based 3-step Scam Guides, <code>🇺🇸 English | 🇮🇳 తెలుగు</code> switch, Admin Analytics.</td></tr>
  <tr><td><strong>FastAPI Backend + ML + OCR + QR</strong></td><td><span class="badge-low">IMPLEMENTED</span></td><td>REST APIs, JWT/bcrypt/RBAC, SSRF-safe lexical URL model (<code>v2.0.0-large</code>), SMS model (<code>v1.0.0</code>), RapidOCR, OpenCV QR decoder, OTP redaction.</td></tr>
  <tr><td><strong>PostgreSQL Schema + Alembic</strong></td><td><span class="badge-low">IMPLEMENTED</span></td><td>11 normalized tables (<code>database/schema.sql</code> + <code>0001_initial_schema.py</code>). Connect live Supabase DB URI when deploying.</td></tr>
  <tr><td><strong>Speak Your Problem (Telugu/EN Voice)</strong></td><td><span class="badge-low">IMPLEMENTED (BROWSER)</span></td><td>Interactive mic card on <code>/dashboard</code> &amp; <code>/scammed</code> using the free browser Web Speech API (<code>te-IN</code> / <code>en-IN</code>); server STT endpoint (<code>501</code>) remains optional for future cloud use.</td></tr>
  <tr><td><strong>External Alerts &amp; Threat Intel</strong></td><td><span class="badge-med">OPTIONAL KEYS</span></td><td>SMTP, Twilio, Google Safe Browsing &amp; VirusTotal turn on when credentials are added to <code>.env</code>.</td></tr>
  <tr><td><strong>Android App (Flutter) &amp; Chrome Extension</strong></td><td><span class="badge-high">FUTURE SCOPE</span></td><td>Scoped in the original proposal PDF, <strong>not implemented</strong> in this web repository.</td></tr>
</table>

<div class="shot" style="margin: 8px 0;">
  <img src="{uri(SHOTS / '10_guides_pictures.png')}" alt="Picture-Based Scam Guides" />
  <div class="cap"><strong>10. Picture-Based Scam Education (7 Categories):</strong> Original, friendly 3-step visual stories (<em>1. How it begins → 2. The trick → 3. Stay safe</em>) with natural English &amp; Telugu explanations.</div>
</div>

<h3>Other Implemented Screens (Modules 8, 9, 11, 13, 14)</h3>
<div class="grid-2">
  <div class="card"><h4>Screenshot Scanner (OCR) — <code>/scan/image</code></h4><p>Upload a JPG/PNG screenshot (max 5 MB). <code>RapidOCR</code> extracts the text in-memory and runs it straight through the SMS fraud detection engine.</p></div>
  <div class="card"><h4>UPI QR Scanner — <code>/scan/qr</code></h4><p>Upload a QR image. <code>OpenCV</code> decodes <code>upi://pay?...</code> and shows Payee Name, UPI ID, Amount, Note &amp; warnings. Never initiates a payment.</p></div>
  <div class="card"><h4>Scam Guides (7 Categories) — <code>/guides</code></h4><p>Bilingual educational cards covering Digital Arrest, Fake KYC, Fake Job, OTP, Bank Impersonation, Lottery &amp; Payment Request scams.</p></div>
  <div class="card"><h4>"I've Been Scammed" &amp; History — <code>/scammed</code>, <code>/history</code>, <code>/reports</code></h4><p>Generates downloadable EN/TE incident report drafts with 1930 &amp; <code>cybercrime.gov.in</code> checklist. Full history with search, filter, pagination &amp; delete.</p></div>
</div>

<!-- ================= CHAPTER 6 ================= -->
<div class="page-break"></div>
<div class="chapter-tag">Chapter 6</div>
<h2>Machine Learning Made Easy (Zero Confusing Math!)</h2>

<div class="box box-analogy">
  <span class="box-title">How Does TF-IDF + Logistic Regression Read an SMS?</span>
  <strong>Step 1 — TF-IDF (Word Importance Score):</strong> Common words like <em>"the", "is", "hello"</em> get low scores. Rare scam words like <em>"digital arrest", "kyc", "blocked", "lucky draw"</em> get high scores.<br/>
  <strong>Step 2 — Logistic Regression (Weighted Voting):</strong> Every word gets a positive (fraud) or negative (safe) weight learned from thousands of real examples. Adding all word weights gives a smooth probability between <strong>0% and 100%</strong>.<br/>
  <strong>Bonus — Why Examiners Love It:</strong> Because each word has an exact weight, we can show the user <em>which exact words</em> pushed the score up — that is true <strong>Explainable AI (XAI)</strong>!
</div>

<div class="box box-viva">
  <span class="box-title">CRITICAL VIVA CONCEPT: Risk Score vs. Model Confidence</span>
  <strong>Risk Score (0–100)</strong> = <em>"How dangerous is this item?"</em> (combines ML probability + Indian scam rules + embedded URL risk).<br/>
  <strong>Model Confidence (0%–100%)</strong> = <em>"How sure is the ML model about its own answer?"</em> If the ML probability is around 0.50 (unclear), confidence is low and CyberShield AI honestly marks the item <strong>UNCERTAIN</strong> instead of guessing!
</div>

<h3>How We Detect Phishing URLs Without Opening Them (28 Lexical Features)</h3>
<p>Our feature extractor inspects <strong>only the URL text itself</strong>: URL length, hostname length, number of dots/hyphens/subdomains/digits, raw IP address (<code>http://192.168.1.55/...</code>), missing HTTPS, <code>@</code> symbol tricks, Punycode (<code>xn--</code>), URL shorteners (<code>bit.ly</code>), suspicious TLDs (<code>.xyz</code>, <code>.top</code>, <code>.click</code>), Shannon entropy (randomness), phishing keywords, and <strong>brand spoofing</strong> (e.g., <code>sbi</code> inside an unofficial domain like <code>sbi-kyc-update.xyz</code>).</p>

<h3>Real SMS Benchmark Results</h3>
<div class="chart-wrap">
  <img src="{uri(ASSETS / 'chart_sms_models.png')}" alt="SMS Model Benchmarks" />
</div>

<table>
  <tr><th>Dataset &amp; Model</th><th>Test Acc</th><th>Precision</th><th>Recall</th><th>F1-Score</th><th>FPR</th><th>Avg Latency</th></tr>
  <tr class="highlight"><td>UCI (5,142) — LogisticRegression <em>(Production)</em></td><td>0.9896</td><td>0.9674</td><td>0.9468</td><td>0.9570</td><td>0.0044</td><td>0.042 ms</td></tr>
  <tr><td>UCI (5,142) — RandomForest</td><td>0.9909</td><td>1.0000</td><td>0.9255</td><td>0.9613</td><td>0.0000</td><td>0.393 ms</td></tr>
  <tr><td>UCI (5,142) — LinearSVC (Calibrated)</td><td>0.9883</td><td>0.9670</td><td>0.9362</td><td>0.9514</td><td>0.0044</td><td>0.041 ms</td></tr>
  <tr><td>UCI (5,142) — MultinomialNB</td><td>0.9845</td><td>0.9881</td><td>0.8830</td><td>0.9326</td><td>0.0015</td><td>0.032 ms</td></tr>
  <tr><td>Large Smishing (72,758) — LinearSVC_Calibrated</td><td>0.9754</td><td>0.9760</td><td>0.9607</td><td>0.9683</td><td>0.0152</td><td>0.035 ms</td></tr>
  <tr><td>Large Smishing (72,758) — LogisticRegression</td><td>0.9748</td><td>0.9708</td><td>0.9647</td><td>0.9678</td><td>0.0187</td><td>0.033 ms</td></tr>
</table>

<div class="avoid-break">
<h3>Real Full Balanced PhiUSIIL URL Benchmark (201,040 Unique URLs — 8.4× Scaled!)</h3>
<div class="chart-wrap">
  <img src="{uri(ASSETS / 'chart_url_models.png')}" alt="URL Model Benchmarks" />
</div>

<table>
  <tr><th>Model (30,156 Held-out Test URLs)</th><th>Val F1</th><th>Test Acc</th><th>Precision</th><th>Recall</th><th>F1-Score</th><th>FPR</th><th>Train / Inf</th></tr>
  <tr class="highlight"><td>LogisticRegression <em>(Production v2.0.0-large)</em></td><td>0.9980</td><td>0.9975</td><td>0.9999</td><td>0.9952</td><td>0.9975</td><td>0.0001</td><td>0.24s / 0.0002 ms</td></tr>
  <tr><td>GradientBoosting</td><td>0.9979</td><td>0.9975</td><td>0.9997</td><td>0.9954</td><td>0.9975</td><td>0.0003</td><td>41.48s / 0.0022 ms</td></tr>
  <tr><td>RandomForest</td><td>0.9975</td><td>0.9971</td><td>0.9996</td><td>0.9947</td><td>0.9971</td><td>0.0004</td><td>6.23s / 0.0031 ms</td></tr>
</table>

<p style="font-size: 7.9pt; color: #475569;"><strong>Data quality note:</strong> In the raw PhiUSIIL CSV (UCI ID 967), <code>label=1</code> means <em>legitimate</em> and <code>label=0</code> means <em>phishing</em> — we inspected the data and inverted it properly! We also mitigated the dataset's HTTPS bias using lexical brand-spoofing, TLD, IP, and shortener rules so <code>https://sbi-kyc-update.xyz</code> is still caught as <strong>HIGH</strong> risk.</p>
</div>

<!-- ================= CHAPTER 7 ================= -->
<div class="page-break"></div>
<div class="chapter-tag">Chapter 7</div>
<h2>Security, Privacy &amp; Honest Limitations</h2>

<div class="grid-2">
  <div class="card" style="border-left:4px solid #059669;">
    <h4>Security Controls Built In</h4>
    <ul style="font-size:8.1pt; margin-left:14px;">
      <li><strong>Bcrypt (12 rounds):</strong> Passwords are never stored in plain text.</li>
      <li><strong>JWT Bearer Auth:</strong> Signed expiring tokens protect private routes.</li>
      <li><strong>Backend RBAC:</strong> Normal users receive HTTP <code>403</code> on <code>/api/admin/*</code>.</li>
      <li><strong>User Data Isolation:</strong> User B cannot view or delete User A's scans (<code>404</code>).</li>
      <li><strong>SSRF-Safe URL Scanning:</strong> Never fetches submitted URLs; flags private/metadata IPs (<code>169.254.169.254</code>).</li>
      <li><strong>Upload Magic Bytes:</strong> Rejects fake <code>.png</code> files containing non-image bytes.</li>
      <li><strong>OTP &amp; Card Redaction:</strong> Masks OTPs and 12–16 digit numbers before DB storage.</li>
      <li><strong>Rate Limiting &amp; Headers:</strong> Protects scan APIs + <code>X-Frame-Options: DENY</code>, <code>nosniff</code>.</li>
    </ul>
  </div>
  <div class="card" style="border-left:4px solid #D97706;">
    <h4>5 Honest Limitations (Never Hide These!)</h4>
    <ul style="font-size:8.1pt; margin-left:14px;">
      <li><strong>Probabilistic AI:</strong> Scores show likelihood — cannot guarantee 100% detection of zero-day scams.</li>
      <li><strong>Browser SMS Limit:</strong> Standard web browsers cannot read a phone's SMS inbox automatically — users paste text or upload screenshots.</li>
      <li><strong>Report Drafts Only:</strong> CyberShield AI does <em>not</em> file official police complaints (directs to <strong>1930</strong> &amp; <code>cybercrime.gov.in</code>).</li>
      <li><strong>Supplemental Corpus:</strong> The CyberShield-IN corpus is a curated supplement for modern Indian scams absent from the 2011 UCI dataset; reported separately.</li>
      <li><strong>Optional External Keys:</strong> Live SMTP email, Twilio SMS, Google Safe Browsing &amp; VirusTotal turn on when credentials are added to <code>.env</code>.</li>
    </ul>
  </div>
</div>

<!-- ================= CHAPTER 8 ================= -->
<div class="chapter-tag" style="margin-top: 8px;">Chapter 8</div>
<h2>How to Run &amp; Test on Your Laptop</h2>
<p style="font-size:8.6pt;">Open <strong>two PowerShell terminals</strong> inside the <code>cybershield-ai/</code> folder:</p>

<pre style="padding:7px 10px; font-size:7.3pt; line-height:1.35;"><strong># Terminal 1 — FastAPI Backend (http://127.0.0.1:8000/docs)</strong>     <strong># Terminal 2 — React Frontend (http://127.0.0.1:5173)</strong>
cd backend &amp;&amp; pip install -r requirements.txt                      cd frontend &amp;&amp; npm install
python -m uvicorn app.main:app --reload --port 8000                npm run dev</pre>

<p style="font-size:8.3pt;"><strong>Secure admin setup (never hardcode passwords!):</strong> Run <code>cd backend ; python scripts/create_admin.py</code> to create or rotate an admin account interactively using hidden input + bcrypt hashing.</p>

<pre style="padding:7px 10px; font-size:7.3pt; line-height:1.35;">python -m pytest tests/ -v                 # Backend + ML + Smart Scan + Model Sync + OCR + QR (8/8 passing)
cd frontend ; npm test                     # Vitest + React Testing Library component tests (8/8 passing)
cd backend  ; python -m alembic upgrade head   # Verify Alembic database migration
python -m ml.train_models                  # Retrain SMS model (UCI 5,142 + CyberShield-IN 126 = 5,268)
python -m ml.large_scale_benchmark         # Retrain URL v2.0.0-large (201,040 PhiUSIIL) + 72K Smishing benchmark</pre>

<!-- ================= CHAPTER 9 ================= -->
<div class="chapter-tag" style="margin-top: 8px;">Chapter 9</div>
<h2>How to Deploy Live to the Internet (4 Easy Steps)</h2>
<div class="grid-4">
  <div class="card" style="border-top:3px solid #0F172A;"><h4>1. GitHub</h4><p>Create a repo &amp; push:<br/><code>git remote add origin &lt;url&gt;</code><br/><code>git push -u origin main</code></p></div>
  <div class="card" style="border-top:3px solid #16A34A;"><h4>2. Supabase DB</h4><p>Create free PostgreSQL project. Copy pooled <code>DATABASE_URL</code> (or run <code>database/schema.sql</code>).</p></div>
  <div class="card" style="border-top:3px solid #4F46E5;"><h4>3. Render API</h4><p>New → Blueprint → select repo (<code>deployment/render.yaml</code>). Paste env vars &amp; deploy.</p></div>
  <div class="card" style="border-top:3px solid #0284C7;"><h4>4. Vercel Web</h4><p>Import repo, set Root Directory to <code>frontend</code> &amp; <code>VITE_API_BASE_URL</code> to Render <code>/api</code> URL.</p></div>
</div>
<div class="box box-warn">
  <span class="box-title">Viva Day Pro Tip</span>
  Render's free tier goes to sleep after 15 minutes of inactivity. <strong>Open <code>https://&lt;your-render-url&gt;/api/health</code> 2 minutes before your presentation</strong> so the first scan is instant!
</div>

<!-- ================= CHAPTER 10 ================= -->
<div class="page-break"></div>
<div class="chapter-tag">Chapter 10</div>
<h2>5-Minute Live Demo Script + Top 20 Viva Q&amp;A</h2>

<div class="box box-viva">
  <span class="box-title">Recommended 5-Minute Live Demo Order</span>
  <strong>1.</strong> Open <code>/login</code> — show Dark/Light &amp; Telugu toggle &amp; 1930 helpline. &nbsp;
  <strong>2.</strong> Login &amp; show <code>/dashboard</code> (matches PDF p.5 layout, live DB counts). &nbsp;
  <strong>3.</strong> <code>/scan/sms</code> — click <strong>Digital Arrest</strong> → Analyze (<strong>100/100 HIGH</strong>) → toggle <strong>తెలుగు</strong>! &nbsp;
  <strong>4.</strong> Click <strong>Legitimate Bank Alert</strong> (LOW + OTP redacted). &nbsp;
  <strong>5.</strong> <code>/scan/url</code> — test <code>https://sbi-kyc-update.xyz/login/verify</code> (HIGH even with HTTPS!). &nbsp;
  <strong>6.</strong> Upload screenshot on <code>/scan/image</code> (OCR) &amp; UPI QR on <code>/scan/qr</code>. &nbsp;
  <strong>7.</strong> <code>/scammed</code> — draft report &amp; download EN/TE summary. &nbsp;
  <strong>8.</strong> Open Notifications Bell &amp; <code>/admin</code> (Overview charts, Models metrics, Reports dropdown, Audit logs).
</div>

<h3>Top 20 Viva Questions &amp; Simple, Confident Answers</h3>

<div class="qa"><p class="q">Q1. What is CyberShield AI in one sentence?</p><p class="a">It is an AI-powered web platform that checks suspicious SMS, URLs, screenshots, and UPI QR codes, assigns a 0–100 risk score, explains the reason in English or Telugu, and guides victims to report via 1930 / cybercrime.gov.in.</p></div>

<div class="qa"><p class="q">Q2. What is your base paper and what gap did you solve?</p><p class="a">Chipa et al., <em>IJACSA</em> (2022) reviewed 68 papers and found ML (26.4%) is the most used method, with malware and phishing as top crimes — but built no working app. We built and evaluated a real, explainable, bilingual platform.</p></div>

<div class="qa"><p class="q">Q3. Why did you choose Logistic Regression for SMS instead of Random Forest?</p><p class="a">Logistic Regression had the best pure-UCI validation F1 (0.9677), ultra-fast inference (0.042 ms), and direct linear coefficients so we can show exact word-level weights for Explainable AI.</p></div>

<div class="qa"><p class="q">Q4. Which datasets did you use and how big are they?</p><p class="a">Three sources: (1) <strong>UCI SMS Spam Collection</strong> (5,142 unique messages), (2) <strong>PhiUSIIL Phishing URLs</strong> (201,040 balanced unique URLs), and (3) a large <strong>Smishing benchmark</strong> (72,758 unique messages) plus a clearly labeled CyberShield-IN supplement for modern Indian scams.</p></div>

<div class="qa"><p class="q">Q5. What is data leakage and how did you prevent it?</p><p class="a">Data leakage is when test data accidentally influences training (giving fake high accuracy). We removed duplicates first, used stratified 70/15/15 splits, and fit TF-IDF/StandardScaler only on the training set.</p></div>

<div class="qa"><p class="q">Q6. Why did you invert the PhiUSIIL label column?</p><p class="a">During dataset inspection, we discovered PhiUSIIL encodes <code>label=1</code> as legitimate and <code>label=0</code> as phishing. Always inspect real rows before training — we inverted it so <code>1 = phishing</code>.</p></div>

<div class="qa"><p class="q">Q7. What is the difference between Risk Score and Model Confidence?</p><p class="a">Risk Score (0–100) combines ML probability with scam/spoofing rules to show danger level. Model Confidence (0–100%) shows how certain the ML model itself is. Near 50/50, we flag <strong>UNCERTAIN</strong> instead of guessing.</p></div>

<div class="qa"><p class="q">Q8. How does your URL scanner stay safe if someone submits a malicious link?</p><p class="a">It uses <strong>purely lexical analysis</strong> (28 features extracted from the URL string). The backend never opens, connects to, or downloads the website — preventing SSRF attacks and malware exposure.</p></div>

<div class="qa"><p class="q">Q9. A scam link uses HTTPS (<code>https://sbi-kyc-update.xyz</code>). Why is it still caught?</p><p class="a">HTTPS only encrypts the connection — it does not prove honesty! Our rules detect brand impersonation (<code>sbi</code> on an unofficial domain), suspicious TLD (<code>.xyz</code>), and phishing keywords (<code>kyc</code>, <code>login</code>, <code>verify</code>).</p></div>

<div class="qa"><p class="q">Q10. How does the Screenshot Scanner work?</p><p class="a">Users upload a JPG/PNG (validated by size &amp; magic bytes). <code>RapidOCR</code> (ONNX Runtime) extracts text in memory — without saving the image to disk — and passes that text straight to the SMS fraud model.</p></div>

<div class="qa"><p class="q">Q11. How does the UPI QR Scanner protect users?</p><p class="a">OpenCV decodes the QR URI (<code>upi://pay?pa=...&amp;pn=...&amp;am=...</code>) and shows the payee name, UPI ID, amount, and fraud warnings <strong>before</strong> you pay. It never initiates a payment, and reminds users that a UPI PIN is never needed to receive money.</p></div>

<div class="qa"><p class="q">Q12. Does a normal web browser read the user's SMS inbox automatically?</p><p class="a">No! Browsers block direct SMS inbox access for security. Our Settings screen states this honestly and supports manual paste or screenshot uploads.</p></div>

<div class="qa"><p class="q">Q13. Why is the CyberShield-IN corpus reported separately from UCI?</p><p class="a">For academic honesty. UCI (2011) predates Indian Digital Arrest, Fake KYC, and UPI scams. Reporting pure UCI metrics separately proves we never inflated our research benchmark with curated samples.</p></div>

<div class="qa"><p class="q">Q14. How do you protect user passwords and sensitive OTPs?</p><p class="a">Passwords use <strong>bcrypt hashing (12 rounds)</strong>; sessions use signed JWTs. A regex redactor scrubs OTPs and 12–16 digit card/Aadhaar-like numbers before saving scan history or reports.</p></div>

<div class="qa"><p class="q">Q15. How is the Admin Dashboard protected?</p><p class="a">With <strong>backend Role-Based Access Control (RBAC)</strong>, not just hidden frontend links. If a normal user calls <code>/api/admin/dashboard</code> directly, FastAPI rejects them with HTTP <code>403 Forbidden</code>.</p></div>

<div class="qa"><p class="q">Q16. Does "I've Been Scammed" mode file a police complaint automatically?</p><p class="a">No. It drafts a structured bilingual incident summary (with reference code &amp; download) and directs users to call <strong>1930</strong> or file officially at <strong>https://cybercrime.gov.in/</strong>.</p></div>

<div class="qa"><p class="q">Q17. What database design did you use?</p><p class="a">A normalized <strong>11-table PostgreSQL schema</strong> (<code>users</code>, <code>user_profiles</code>, <code>user_settings</code>, <code>auth_tokens</code>, <code>scan_records</code>, <code>detection_results</code>, <code>incident_reports</code>, <code>trusted_contacts</code>, <code>notifications</code>, <code>model_versions</code>, <code>admin_audit_logs</code>) with foreign keys, indexes, and Alembic migrations.</p></div>

<div class="qa"><p class="q">Q18. How is Family Alert privacy-safe?</p><p class="a">It requires explicit consent before adding a trusted contact, and only sends a high-level risk alert (e.g., "HIGH-risk Digital Arrest alert") — never the user's raw sensitive SMS content.</p></div>

<div class="qa"><p class="q">Q19. What tests verify your application works?</p><p class="a"><strong>8/8 pytest tests</strong> (auth, RBAC, isolation, SMS, URL, SSRF, OTP redaction, smart scan, speech 501, real OCR, real UPI QR, live .joblib model sync, ML unit tests) + <strong>8/8 Vitest component tests</strong> (traffic-light, Simple/Advanced mode, language switch, tel:1930, illustrations). Final manual acceptance testing is reserved for the project owner.</p></div>

<div class="qa"><p class="q">Q20. What is your future work / enhancement scope?</p><p class="a">Adding the scoped Flutter Android app &amp; Chrome extension sharing the same FastAPI backend, more Indian languages (Hindi, Tamil, Kannada), voice-call scam audio detection, and on-device offline ML models.</p></div>

<div style="text-align:center; margin-top: 14px; padding-top: 10px; border-top: 1px solid #CBD5E1; font-size: 8pt; color: #64748B;">
  <strong>CyberShield AI</strong> — Tirumala Engineering College • CSE Final-Year Project (2026–2027) • Generated from verified code, real datasets &amp; live screenshots.
</div>

</body>
</html>
"""


def main() -> None:
    HTML_OUT.write_text(build_html(), encoding="utf-8")
    chrome = Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe")
    if not chrome.exists():
        chrome = Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe")

    cmd = [
        str(chrome),
        "--headless=new",
        "--disable-gpu",
        "--no-pdf-header-footer",
        f"--print-to-pdf={PDF_OUT}",
        HTML_OUT.resolve().as_uri(),
    ]
    print("Rendering PDF with:", chrome.name)
    proc = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
    if proc.returncode != 0:
        raise RuntimeError(f"Chrome PDF export failed: {proc.stderr}")
    size_kb = PDF_OUT.stat().st_size / 1024
    print(f"PDF generated: {PDF_OUT} ({size_kb:.1f} KB)")


if __name__ == "__main__":
    main()
