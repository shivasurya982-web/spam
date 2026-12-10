# ShieldMail NLP — Spam Email Classifier

A full-stack **Spam Email Classification** web application powered by **Natural Language Processing (NLP)**, **TF-IDF feature extraction**, and **Multinomial Naive Bayes**, paired with a **Flask REST API** and a responsive **React + Vite + Tailwind CSS** cybersecurity dashboard.

Trained exclusively on **genuine labelled emails** from the **Apache SpamAssassin Public Corpus** (`5,922` deduplicated RFC 2822 emails), with zero external paid APIs, zero fabricated predictions, and real test-set telemetry.

---

## Table of Contents

1. [Project Introduction](#1-project-introduction)
2. [Problem Statement](#2-problem-statement)
3. [Project Objectives](#3-project-objectives)
4. [Main Features](#4-main-features)
5. [Technology Stack](#5-technology-stack)
6. [What is NLP?](#6-what-is-nlp)
7. [What is Text Classification?](#7-what-is-text-classification)
8. [What is Tokenization?](#8-what-is-tokenization)
9. [What are Stopwords?](#9-what-are-stopwords)
10. [What is Stemming?](#10-what-is-stemming)
11. [What is TF-IDF?](#11-what-is-tf-idf)
12. [What is Naive Bayes?](#12-what-is-naive-bayes)
13. [How the Classifier Works & System Architecture](#13-how-the-classifier-works--system-architecture)
14. [Dataset Source & Description](#14-dataset-source--description)
15. [Model Training Procedure](#15-model-training-procedure)
16. [Evaluation Results](#16-evaluation-results)
17. [Folder Structure](#17-folder-structure)
18. [Installation Instructions](#18-installation-instructions)
19. [Backend Execution](#19-backend-execution)
20. [Frontend Execution](#20-frontend-execution)
21. [API Documentation](#21-api-documentation)
22. [Evaluation Plots & Screenshots](#22-evaluation-plots--screenshots)
23. [Limitations](#23-limitations)
24. [Future Improvements](#24-future-improvements)
25. [Deployment & GitHub Guide](#25-deployment--github-guide)
26. [Author Information](#26-author-information)

---

## 1. Project Introduction

**ShieldMail NLP** is an end-to-end machine learning web application that inspects raw email subjects and bodies and classifies each message as **Spam** or **Not Spam (Ham)**. Beyond returning a binary label, the application surfaces genuine Naive Bayes class probabilities, text signal telemetry (URLs, currency symbols, numbers, exclamations), and exact per-token log-odds indicators derived directly from the trained model.

## 2. Problem Statement

Unsolicited bulk email (spam) and phishing messages waste user time, clutter inboxes, and carry credential-harvesting links or financial scams. At the same time, overly aggressive keyword rules cause **false positives**—silently hiding legitimate work correspondence, invoices, password resets, or newsletters. Building an effective spam filter requires balancing **high spam recall** with **very low false positive rates** using statistical NLP models trained on real email data.

## 3. Project Objectives

- Build an authentic NLP preprocessing pipeline that preserves spam indicators (URLs, currency signs, numbers, percentages) rather than blindly deleting them.
- Train and evaluate a **Multinomial Naive Bayes** classifier on genuine email data without data leakage.
- Benchmark **Multinomial Naive Bayes (TF-IDF)** against **Multinomial Naive Bayes (CountVectorizer)**, **Logistic Regression**, and **Linear SVM**.
- Persist the unified `scikit-learn` `Pipeline` (`spam_classifier.joblib`) so training and inference share identical preprocessing and vectorization.
- Expose clean REST API endpoints via **Flask** and connect them to a responsive **React + Tailwind CSS** dashboard.
- Provide thorough automated tests (`pytest`) and clear documentation.

## 4. Main Features

- **Email Analyzer:** Paste email subject and body separately (or combined), view live word & character counts, load one-click example spam/legitimate/newsletter messages, and inspect classification results with token log-odds indicators.
- **Model Performance Dashboard:** Live telemetry loaded directly from `/api/metrics`, displaying accuracy, spam precision, spam recall, F1-score, ROC-AUC, interactive confusion matrix, dataset distribution, preprocessing CV comparison, and multi-model comparison charts.
- **How It Works & About Pages:** Visual step-by-step walkthrough of the NLP pipeline, Bayes' theorem explanation, dataset attribution, and honest model limitations.
- **Automated Testing:** Unit and integration tests covering preprocessing, model loading, edge cases (empty text, oversized text, special characters, URLs, currency), and all Flask API endpoints.

## 5. Technology Stack

| Layer | Technologies |
| :--- | :--- |
| **Language & Data** | Python 3.12, Pandas, NumPy |
| **Machine Learning & NLP** | Scikit-learn, NLTK, Joblib, Matplotlib, Seaborn, BeautifulSoup4 |
| **Backend API** | Flask, Flask-CORS, Gunicorn |
| **Frontend UI** | React 18, Vite, React Router, Tailwind CSS, Lucide React Icons |
| **Testing & Tooling** | Pytest, Git, GitHub |

---

## 6. What is NLP?

**Natural Language Processing (NLP)** is a subfield of Artificial Intelligence that enables computers to clean, structure, and extract statistical or semantic patterns from human text (such as emails, articles, or chat messages).

## 7. What is Text Classification?

**Text classification** is a supervised machine learning task where a model learns from labelled examples (e.g., emails tagged as `Spam` or `Ham`) to automatically assign new, unseen text documents into predefined categories.

## 8. What is Tokenization?

**Tokenization** splits a continuous string of text into smaller discrete units called **tokens** (usually words, numbers, or special indicator markers). For example, `"Claim $500 now!"` becomes `["claim", "currencytoken", "numbertoken", "now", "exclamationtoken"]`.

## 9. What are Stopwords?

**Stopwords** are frequent structural words (like `"the"`, `"is"`, `"at"`, `"which"`) that carry little topic information on their own. Removing common stopwords shrinks vocabulary noise, though our pipeline intentionally preserves negation and urgency words (`"not"`, `"never"`, `"now"`, `"only"`) because they help distinguish legitimate messages from scams.

## 10. What is Stemming?

**Stemming** reduces related word forms to a common root by trimming suffixes (e.g., `"claiming"`, `"claimed"`, and `"claims"` all become `"claim"` using the Porter Stemmer). This helps the model recognize shared meaning across word variations.

## 11. What is TF-IDF?

**TF-IDF (Term Frequency–Inverse Document Frequency)** converts text tokens into numerical weights:
- **Term Frequency (TF):** How often a token appears in the current email (we use sublinear TF, $1 + \log(\text{tf})$, so repeated words have diminishing impact).
- **Inverse Document Frequency (IDF):** Down-weights tokens that appear in almost every email (like `"hello"` or `"email"`) and boosts tokens that are distinctive to specific emails.

## 12. What is Naive Bayes?

**Multinomial Naive Bayes** is a probabilistic classifier based on **Bayes' Theorem**. It assumes that words contribute independently to the probability of a message being spam ("naive" independence assumption). Despite its simplicity, it is fast, resistant to overfitting on sparse text features, and naturally outputs class probabilities and interpretable per-word log-odds.

---

## 13. How the Classifier Works & System Architecture

```mermaid
flowchart LR
    U[User / Browser] -->|Subject + Body| FE[React + Vite Frontend]
    FE -->|POST /api/predict| API[Flask REST API]
    FE -->|GET /api/metrics| API
    API --> VAL[Payload Validator]
    VAL --> PIPE[Saved scikit-learn Pipeline<br/>spam_classifier.joblib]

    subgraph PIPE [Unified Training & Inference Pipeline]
        P1[EmailTextPreprocessor<br/>Lowercase + Indicator Tokens +<br/>Curated Stopwords + Porter Stemmer]
        P2[TfidfVectorizer<br/>Unigrams & Bigrams]
        P3[Multinomial Naive Bayes<br/>alpha = 0.05]
        P1 --> P2 --> P3
    end

    PIPE -->|Label, Probabilities, Log-Odds| API
    API -->|JSON Response| FE
```

1. **Input Validation:** Flask validates JSON types and enforces character limits (`3` to `50,000` characters).
2. **Preprocessing (`EmailTextPreprocessor`):** Converts text to lowercase, maps URLs (`urltoken`), emails (`emailtoken`), currency signs (`currencytoken`), percentages (`percenttoken`), numbers (`numbertoken`), and exclamation bursts (`exclamationtoken`), strips remaining punctuation, removes curated stopwords, and applies Porter stemming.
3. **Vectorization (`TfidfVectorizer`):** Transforms normalized tokens into a 25,000-feature unigram + bigram TF-IDF sparse vector.
4. **Probabilistic Scoring (`MultinomialNB`):** Computes $P(\text{Ham} \mid \mathbf{x})$ and $P(\text{Spam} \mid \mathbf{x})$ and extracts exact token log-odds $\Delta_i = x_i \cdot (\log P(w_i \mid \text{Spam}) - \log P(w_i \mid \text{Ham}))$.

---

## 14. Dataset Source & Description

- **Dataset:** [Apache SpamAssassin Public Corpus](https://spamassassin.apache.org/old/publiccorpus/)
- **Content Type:** **Genuine RFC 2822 email messages** (Subject + decoded body) — **not SMS messages**.
- **Archives Used:**
  - `20030228_easy_ham.tar.bz2` (`2,472` clean emails)
  - `20030228_easy_ham_2.tar.bz2` (`1,389` clean emails)
  - `20030228_hard_ham.tar.bz2` (`248` clean emails — legitimate newsletters/HTML mail)
  - `20030228_spam.tar.bz2` (`482` clean emails)
  - `20050311_spam_2.tar.bz2` (`1,331` clean emails)
- **Cleaning & Leakage Prevention:** Raw SMTP/mailing-list headers (`Received:`, `X-Spam-Status:`) are stripped so the classifier learns purely from email `Subject` + body. Two tiny/empty emails and `122` exact duplicates were removed from `6,044` parsed emails, leaving **`5,922` clean unique emails**:
  - **Ham (Legitimate):** `4,109` (`69.39%`)
  - **Spam:** `1,813` (`30.61%`)

## 15. Model Training Procedure

1. Split `5,922` clean emails into a **stratified 80/20 train/test split** (`4,737` training / `1,185` held-out test, `random_state=42`).
2. Compare preprocessing strategies on the training set using **5-fold Stratified Cross-Validation** (zero test leakage).
3. Tune Multinomial Naive Bayes Laplace smoothing $\alpha \in \{0.05, 0.1, 0.25, 0.5, 1.0\}$ via 5-fold CV on the training set ($\alpha = 0.05$ achieved the highest CV F1 of `0.9693`).
4. Train and benchmark all candidate models on the identical train/test split and export `backend/models/spam_classifier.joblib` + `backend/models/evaluation_metrics.json`.

## 16. Evaluation Results

All metrics below are measured directly on the **1,185 unseen held-out test emails** (`822` Ham, `363` Spam):

| Model | Accuracy | Spam Precision | Spam Recall | Spam F1 | False Positives | False Negatives | ROC-AUC |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Multinomial Naive Bayes (TF-IDF, $\alpha=0.05$)** *(Selected)* | **98.06%** | **97.75%** | **95.87%** | **96.80%** | **8** | **15** | **0.9972** |
| Multinomial Naive Bayes (CountVectorizer / BoW) | 97.55% | 97.99% | 93.94% | 95.92% | 7 | 22 | 0.9933 |
| Logistic Regression (TF-IDF) | 98.23% | 98.31% | 95.87% | 97.07% | 6 | 15 | 0.9981 |
| Support Vector Machine — LinearSVC (TF-IDF) | 98.82% | 98.07% | 98.07% | 98.07% | 7 | 7 | 0.9990 |

### Multinomial Naive Bayes Confusion Matrix (`1,185` Test Emails)

- **True Negatives (Legitimate kept safe):** `814`
- **False Positives (Legitimate flagged as Spam):** `8` (`0.97%` false positive rate)
- **False Negatives (Spam missed):** `15`
- **True Positives (Spam caught):** `348`

> **Why False Positives Matter:** Incorrectly routing a legitimate email into a spam folder can hide job offers, bank alerts, invoices, or password resets. Keeping false positives low (`0.97%`) is critical for real-world usability.

---

## 17. Folder Structure

```text
spam-email-classifier/
├── frontend/
│   ├── public/logo.svg
│   ├── src/
│   │   ├── components/ (Navbar, EmailInput, PredictionResult, MetricCard, ConfusionMatrix, Footer)
│   │   ├── pages/ (Home, Analyzer, Dashboard, HowItWorks, About)
│   │   ├── services/predictionService.js
│   │   ├── App.jsx
│   │   ├── main.jsx
│   │   └── index.css
│   ├── package.json
│   └── vite.config.js
├── backend/
│   ├── dataset/README.md
│   ├── models/
│   │   ├── spam_classifier.joblib
│   │   └── evaluation_metrics.json
│   ├── nlp/
│   │   ├── preprocessing.py
│   │   └── feature_extraction.py
│   ├── training/
│   │   ├── download_dataset.py
│   │   ├── compare_models.py
│   │   ├── train.py
│   │   └── evaluate.py
│   ├── utils/
│   │   ├── metrics.py
│   │   └── validation.py
│   ├── app.py
│   ├── config.py
│   └── requirements.txt
├── tests/
│   ├── test_preprocessing.py
│   ├── test_model.py
│   └── test_api.py
├── docs/
│   ├── architecture.md
│   ├── nlp_explanation.md
│   └── screenshots/
├── .gitignore
├── LICENSE
└── README.md
```

---

## 18. Installation Instructions

```bash
# 1. Clone the repository
git clone https://github.com/shivasurya982-web/spam.git
cd spam

# 2. Create and activate a Python virtual environment
python -m venv .venv
# Windows PowerShell:
.\.venv\Scripts\Activate.ps1
# macOS/Linux:
# source .venv/bin/activate

# 3. Install backend dependencies
pip install -r backend/requirements.txt

# 4. Install frontend dependencies
cd frontend
npm install
cd ..
```

## 19. Backend Execution

*(Optional)* Re-download the dataset and retrain the model from scratch:

```bash
python -m backend.training.download_dataset
python -m backend.training.train
python -m backend.training.evaluate
```

Run both servers together with one command:

```bash
python run_app.py
```

Or run them separately:

Start the Flask REST API (runs on `http://127.0.0.1:5000`):

```bash
python -m backend.app
```

Run the automated test suite:

```bash
pytest -v
```

## 20. Frontend Execution

In a second terminal, start the Vite React development server (runs on `http://localhost:5173` and proxies `/api/*` to Flask):

```bash
cd frontend
npm run dev
```

Build for production:

```bash
cd frontend
npm run build
```

---

## 21. API Documentation

### `GET /api/health`
Returns service readiness and whether the trained pipeline and metrics are loaded.

```json
{
  "status": "healthy",
  "service": "Spam Email Classifier API",
  "model_loaded": true,
  "metrics_loaded": true
}
```

### `POST /api/predict`
Classifies email content (`subject` + `body`, or combined `text`).

**Request:**
```json
{
  "subject": "URGENT: Claim $1,500 bonus",
  "body": "Click http://claim-offer.example.com now for 100% FREE cash!"
}
```

**Response (`200 OK`):**
```json
{
  "prediction": "spam",
  "label": "Spam",
  "is_spam": true,
  "confidence": 0.9942,
  "probabilities": { "ham": 0.0058, "spam": 0.9942 },
  "explanation": "Classified as Spam because the Multinomial Naive Bayes model estimated...",
  "indicators": {
    "spam_indicators": [{ "term": "free", "impact_score": 0.412 }],
    "ham_indicators": []
  },
  "text_stats": {
    "char_count": 96,
    "word_count": 14,
    "url_count": 1,
    "currency_symbol_count": 1,
    "number_count": 2,
    "exclamation_count": 1,
    "uppercase_ratio": 0.1579
  }
}
```

**Error Responses:** `400 Bad Request` for empty/oversized/invalid JSON inputs; `503 Service Unavailable` if the model file is missing.

### `POST /api/predict-eml`
Uploads an `.eml` or `.txt` email file (`multipart/form-data` field `file`), extracts its subject and body, and returns the prediction, probabilities, and explanation.

### `GET /api/metrics`
Returns the full test evaluation JSON (`metrics`, `dataset`, `model_comparison`, `preprocessing_comparison`, `alpha_tuning`).

### `GET /api/model-info`
Returns model hyperparameters, vocabulary size, preprocessing configuration, and dataset metadata.

---

## 22. Evaluation Plots & Screenshots

Generated directly during model training in `docs/screenshots/`:

- [Class Distribution Chart](docs/screenshots/class_distribution.png)
- [Confusion Matrix Heatmap](docs/screenshots/confusion_matrix.png)
- [Model Comparison Chart](docs/screenshots/model_comparison.png)

---

## 23. Limitations

- **No model is 100% accurate:** In test evaluation, 8 legitimate emails were flagged as spam and 15 spam emails slipped through.
- **Independent token assumption:** Multinomial Naive Bayes evaluates word and bigram frequencies independently and does not understand sarcasm, complex reasoning, or HTML layout tricks.
- **Historical corpus era:** SpamAssassin Public Corpus emails originate from 2002–2005; modern phishing lures (e.g., MFA fatigue, modern crypto scams) require periodic retraining on newer labelled mail.
- **Content-only scope:** Real enterprise mail gateways combine NLP with sender authentication (`SPF`, `DKIM`, `DMARC`), domain reputation, and attachment sandboxing.

## 24. Future Improvements

- Retrain periodically with modern labelled phishing/ham datasets to prevent concept drift.
- Add threshold calibration sliders so administrators can tune the precision/recall trade-off for strict low-false-positive policies.
- Support `.eml` file drag-and-drop upload in the React frontend.
- Package backend and frontend with Docker Compose for one-command deployment.

## 25. Deployment & GitHub Guide

### Pushing to GitHub
```bash
git init
git add .
git commit -m "feat: complete Spam Email Classifier with NLP, Naive Bayes, Flask API, and React UI"
git branch -M main
git remote add origin https://github.com/shivasurya982-web/spam.git
git push -u origin main
```
*(Note: `.venv/`, `node_modules/`, and raw dataset archives in `backend/dataset/raw/` are excluded via `.gitignore`, while the trained `spam_classifier.joblib` pipeline is included and reproducible via `python -m backend.training.train`.)*

### Production Deployment (Single Render Web Service — Free Plan Supported)
- **Language:** `Python 3`
- **Build Command:**
  ```bash
  pip install -r backend/requirements.txt && python -c "from backend.nlp.preprocessing import ensure_nltk_resources; ensure_nltk_resources()" && npm --prefix frontend install && npm --prefix frontend run build
  ```
- **Start Command:**
  ```bash
  gunicorn backend.app:app --bind 0.0.0.0:$PORT --workers 1 --timeout 120
  ```
- Flask automatically serves the built `frontend/dist` React application alongside `/api/*` on the same domain.

## 26. Author Information

- **Project:** ShieldMail NLP — Spam Email Classifier
- **Role:** Machine Learning & Full-Stack Internship Submission
- **Licence:** [MIT License](LICENSE)
