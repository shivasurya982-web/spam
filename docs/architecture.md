# System Architecture — Spam Email Classifier

## Overview

The application is split into three decoupled layers:

1. **Offline ML & Data Pipeline (`backend/training/` + `backend/nlp/`):**
   - Downloads and cleans the Apache SpamAssassin Public Corpus (`easy_ham`, `easy_ham_2`, `hard_ham`, `spam`, `spam_2`).
   - Extracts strictly `Subject` + decoded body (`text/plain` / stripped `text/html`) to prevent SMTP/mailing-list header leakage.
   - Fits a unified `scikit-learn` `Pipeline` (`EmailTextPreprocessor` → `TfidfVectorizer` → `MultinomialNB`) and exports `spam_classifier.joblib` + `evaluation_metrics.json`.

2. **Flask REST API (`backend/app.py`):**
   - Loads the persisted `spam_classifier.joblib` pipeline once at startup so inference executes the exact same preprocessing and vectorization steps used during training.
   - Exposes `/api/health`, `/api/predict`, `/api/metrics`, and `/api/model-info` with strict input validation and HTTP status codes.

3. **React + Vite Cybersecurity UI (`frontend/`):**
   - Responsive single-page application styled with Tailwind CSS and Lucide React icons.
   - Communicates with Flask over JSON REST calls (`/api/*`), proxied via Vite during local development.

## Architecture Diagram

```mermaid
flowchart LR
    U[User / Browser] -->|Enter Subject & Body| FE[React + Vite Frontend]
    FE -->|POST /api/predict| API[Flask REST API]
    FE -->|GET /api/metrics| API
    FE -->|GET /api/health| API

    API -->|Validate Input| VAL[Input Validator]
    VAL -->|Combined Text| PIPE[Saved sklearn Pipeline<br/>spam_classifier.joblib]

    subgraph PIPE [Consistent Training & Inference Pipeline]
        P1[EmailTextPreprocessor<br/>Lowercase + Indicator Tokens +<br/>Stopwords + Porter Stemmer]
        P2[TfidfVectorizer<br/>Unigrams & Bigrams]
        P3[Multinomial Naive Bayes<br/>Class Probabilities & Log-Odds]
        P1 --> P2 --> P3
    end

    PIPE -->|Prediction + Probabilities +<br/>Token Log-Odds| API
    API -->|JSON Response| FE
    METRICS[(evaluation_metrics.json)] --> API
```

## Offline Training Flow

```mermaid
flowchart TD
    RAW[Apache SpamAssassin<br/>.tar.bz2 Archives] --> PARSE[Parse Subject & Body<br/>Strip HTML, Drop Empty & Duplicates]
    PARSE --> CSV[(spamassassin_emails.csv)]
    CSV --> SPLIT[Stratified 80/20 Train/Test Split]
    SPLIT -->|80% Train| CV[5-Fold Stratified CV<br/>Compare Preprocessing & Tune Alpha]
    CV --> TRAIN[Fit MNB, Logistic Regression & Linear SVM]
    SPLIT -->|20% Held-Out Test| EVAL[Evaluate All Models Without Leakage]
    TRAIN --> EVAL
    EVAL --> ART1[(spam_classifier.joblib)]
    EVAL --> ART2[(evaluation_metrics.json)]
    EVAL --> CHARTS[Matplotlib / Seaborn Plots]
```
