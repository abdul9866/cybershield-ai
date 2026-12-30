# CyberShield AI — Large-Scale Dataset Benchmark Report

**Generated:** 2026-12-30T09:52:39.905090+00:00

## 1. Large-Scale SMS / Smishing Benchmark

- **Source:** `shaghayegh-hp/Smishing_Dataset (Combined-Labeled-Dataset.csv)`
- **Raw → Cleaned Unique:** 84,863 → **72,758 messages**
- **Class Distribution:** Legitimate: 44,231 | Spam/Smishing: 28,527
- **Split (Train / Val / Test):** 50,930 / 10,914 / 10,914

| Model | Accuracy | Precision | Recall | F1-Score | FPR | Train (s) | Inf (ms) | Cross-UCI F1 | Cross-UCI FPR |
|-------|----------|-----------|--------|----------|-----|-----------|----------|--------------|---------------|
| LogisticRegression | 0.9748 | 0.9708 | 0.9647 | 0.9678 | 0.0187 | 4.34 | 0.0326 | 0.9557 | 0.0073 |
| MultinomialNB | 0.9628 | 0.9540 | 0.9509 | 0.9525 | 0.0295 | 3.34 | 0.0358 | 0.9104 | 0.0133 |
| LinearSVC_Calibrated | 0.9754 | 0.9760 | 0.9607 | 0.9683 | 0.0152 | 4.67 | 0.0345 | 0.9752 | 0.0031 |

> **Academic Insight:** Evaluating cross-dataset generalization onto the clean **UCI SMS Spam Collection** shows why we kept the clean UCI + CyberShield-IN production SMS model instead of blindly overwriting it with noisy telecom-merged labels (notice higher cross-dataset FPR).

## 2. Full Balanced PhiUSIIL Phishing URL Benchmark (8.4× Larger)

- **Source:** PhiUSIIL Phishing URL Dataset (UCI Machine Learning Repository ID 967)
- **Raw → Unique → Full Balanced:** 235,795 → 235,370 → **201,040 URLs**
- **Lexical Feature Extraction Time:** 35.12s (28 features, SSRF-safe)
- **Split (Train / Val / Test):** 140,728 / 30,156 / 30,156
- **Updated Production Artifact:** `LogisticRegression` v2.0.0-large (0.00 MB)

| Model | Val F1 | Test Accuracy | Precision | Recall | F1-Score | FPR | Train (s) | Inf (ms) | Confusion Matrix (TN/FP/FN/TP) |
|-------|--------|---------------|-----------|--------|----------|-----|-----------|----------|--------------------------------|
| LogisticRegression | 0.9980 | 0.9975 | 0.9999 | 0.9952 | 0.9975 | 0.0001 | 0.24 | 0.0002 | 15,076 / 2 / 73 / 15,005 |
| RandomForest | 0.9975 | 0.9971 | 0.9996 | 0.9947 | 0.9971 | 0.0004 | 6.23 | 0.0031 | 15,072 / 6 / 80 / 14,998 |
| GradientBoosting | 0.9979 | 0.9975 | 0.9997 | 0.9954 | 0.9975 | 0.0003 | 41.48 | 0.0022 | 15,074 / 4 / 70 / 15,008 |
