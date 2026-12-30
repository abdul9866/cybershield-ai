# CyberShield AI — Machine Learning Evaluation Report

> **Active Production Model Audit (Verified from `.joblib` Artifacts):**
> - **SMS Fraud Detector (`trained_models/sms_fraud_model.joblib`):** `v1.0.0` — `TF-IDF (1-2 grams) + Logistic Regression (balanced)` (5,142 deduplicated UCI SMS + 126 CyberShield-IN supplement = 5,268 total).
> - **Phishing URL Detector (`trained_models/phishing_url_model.joblib`):** **`v2.0.0-large` — `LogisticRegression` (StandardScaler + LogisticRegression)** trained on **201,040 balanced PhiUSIIL URLs** (Acc `0.9975`, P `0.9999`, R `0.9952`, F1 `0.9975`, FPR `0.0001`). See [`LARGE_SCALE_BENCHMARK.md`](LARGE_SCALE_BENCHMARK.md).
> - *The 24,000-sample `RandomForest v1.0.0` table below is retained strictly as the initial baseline comparison.*

**Generated:** 2026-12-30T09:00:41.120498+00:00

All metrics below were produced by running `python -m ml.train_models` on real held-out test splits with zero data leakage.

## 1. SMS Fraud Detection

- **Primary Benchmark Dataset:** UCI SMS Spam Collection (Almeida & Hidalgo, 2011) (CC BY 4.0 / UCI Machine Learning Repository)
- **Raw → Deduplicated:** 5572 → 5142 messages
- **Class Distribution (UCI):** {'legitimate': 4515, 'fraud_spam': 627}
- **Indian Scam Supplement:** CyberShield-IN Supplemental Corpus (synthetic/curated demonstration set) (126 messages — clearly labeled supplemental corpus, evaluated separately)
- **Selected Production Model:** TF-IDF (1-2 grams) + Logistic Regression
- **Rationale:** Best pure-UCI validation F1 was LogisticRegression (0.9677). Logistic Regression was selected for production inference because it achieves comparable accuracy/F1 while offering direct linear feature coefficients for exact token-level Explainable AI attributions and calibrated probabilities.

### Pure UCI SMS Spam Collection — Model Comparison (Held-out Test Set)

| Model | Val F1 | Test Accuracy | Precision | Recall | F1-Score | FPR | Avg Latency (ms) |
|-------|--------|---------------|-----------|--------|----------|-----|------------------|
| LogisticRegression | 0.9677 | 0.9896 | 0.9674 | 0.9468 | 0.9570 | 0.0044 | 0.042 |
| MultinomialNB | 0.9670 | 0.9845 | 0.9881 | 0.8830 | 0.9326 | 0.0015 | 0.032 |
| LinearSVC_Calibrated | 0.9677 | 0.9883 | 0.9670 | 0.9362 | 0.9514 | 0.0044 | 0.041 |
| RandomForest | 0.9670 | 0.9909 | 1.0000 | 0.9255 | 0.9613 | 0.0000 | 0.393 |

### Production SMS Model (UCI + CyberShield-IN Supplement)

| Evaluation Split | Accuracy | Precision | Recall | F1-Score | FPR | Confusion Matrix (TN/FP/FN/TP) |
|------------------|----------|-----------|--------|----------|-----|--------------------------------|
| Pure UCI Held-out Test | 0.9883 | 0.9670 | 0.9362 | 0.9514 | 0.0044 | 675 / 3 / 6 / 88 |
| Indian Scam Supplement Test | 0.9375 | 0.9167 | 1.0000 | 0.9565 | 0.2000 | 8 / 2 / 0 / 22 |
| Combined Held-out Test | 0.9863 | 0.9565 | 0.9483 | 0.9524 | 0.0073 | 683 / 5 / 6 / 110 |

**Top fraud-indicative n-grams:** `numtoken, phonetoken, urltoken, to numtoken, txt, call phonetoken, text, reply, call, your, mobile, free, immediately, 150p, to`

## 2. Phishing URL Detection

- **Dataset:** PhiUSIIL Phishing URL Dataset (Prasad & Chandra, UCI ML Repository ID 967) (CC BY 4.0)
- **Raw → Unique → Balanced Sample:** 235,795 → 235,370 → 24,000
- **Label Note:** Original PhiUSIIL label=1 is legitimate and label=0 is phishing; inverted to is_phishing=1.
- **Feature Extraction:** 28 features — Purely lexical/structural (never fetches submitted URLs — SSRF safe)
- **Selected Production Model:** RandomForest

### Phishing URL — Model Comparison (Held-out Test Set)

| Model | Val F1 | Test Accuracy | Precision | Recall | F1-Score | FPR | Avg Latency (ms) |
|-------|--------|---------------|-----------|--------|----------|-----|------------------|
| LogisticRegression | 0.9975 | 0.9947 | 1.0000 | 0.9894 | 0.9947 | 0.0000 | 0.000 |
| RandomForest | 0.9986 | 0.9950 | 0.9994 | 0.9906 | 0.9950 | 0.0006 | 0.025 |
| GradientBoosting | 0.9983 | 0.9947 | 0.9983 | 0.9911 | 0.9947 | 0.0017 | 0.003 |

### Top URL Feature Importances

| Feature | Importance |
|---------|------------|
| `uses_https` | 0.3994 |
| `num_slashes` | 0.1818 |
| `path_length` | 0.1283 |
| `num_subdomains` | 0.0579 |
| `digit_ratio` | 0.0476 |
| `num_digits` | 0.0437 |
| `url_length` | 0.0396 |
| `has_suspicious_tld` | 0.0280 |
| `url_entropy` | 0.0224 |
| `num_dots` | 0.0146 |
| `hostname_entropy` | 0.0138 |
| `hostname_length` | 0.0111 |

## 3. Known Limitations & Academic Disclosure

1. **Probabilistic predictions:** AI scores indicate statistical likelihood based on training data and cannot guarantee detection of zero-day or novel social-engineering fraud.
2. **HTTPS bias mitigation:** Public datasets like PhiUSIIL contain higher proportions of HTTPS URLs among legitimate sites; CyberShield AI augments ML predictions with lexical brand-spoofing, suspicious TLD, IP-literal, and shortener indicators.
3. **Supplemental Indian corpus:** The CyberShield-IN corpus is a curated supplemental demonstration set covering Indian-specific scam categories (Digital Arrest, KYC, UPI, Fake Job) absent from the 2011 UCI dataset; its evaluation is reported separately from the pure UCI benchmark.
4. **Purely lexical URL scanning:** URLs are never fetched or executed, protecting users and servers from SSRF and malicious payloads.
