"""Centralized configuration for paths, dataset sources, and ML hyperparameters."""

from pathlib import Path
import os

BASE_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = BASE_DIR.parent

DATASET_DIR = BASE_DIR / "dataset"
RAW_DATASET_DIR = DATASET_DIR / "raw"
PROCESSED_DATASET_DIR = DATASET_DIR / "processed"
PROCESSED_CSV_PATH = PROCESSED_DATASET_DIR / "spamassassin_emails.csv"

MODELS_DIR = BASE_DIR / "models"
MODEL_ARTIFACT_PATH = MODELS_DIR / "spam_classifier.joblib"
METRICS_JSON_PATH = MODELS_DIR / "evaluation_metrics.json"
CHARTS_DIR = PROJECT_ROOT / "docs" / "screenshots"
FRONTEND_DIST_DIR = PROJECT_ROOT / "frontend" / "dist"

# SpamAssassin Public Corpus archives (official Apache archive)
SPAMASSASSIN_BASE_URL = "https://spamassassin.apache.org/old/publiccorpus/"
SPAMASSASSIN_ARCHIVES = [
    {"filename": "20030228_easy_ham.tar.bz2", "label": 0, "category": "easy_ham"},
    {"filename": "20030228_easy_ham_2.tar.bz2", "label": 0, "category": "easy_ham_2"},
    {"filename": "20030228_hard_ham.tar.bz2", "label": 0, "category": "hard_ham"},
    {"filename": "20030228_spam.tar.bz2", "label": 1, "category": "spam"},
    {"filename": "20050311_spam_2.tar.bz2", "label": 1, "category": "spam_2"},
]

RANDOM_STATE = 42
TEST_SIZE = 0.20

# Input validation bounds
MAX_EMAIL_CHARS = 50000
MIN_EMAIL_CHARS = 3

# Flask server settings
FLASK_HOST = os.environ.get("FLASK_HOST", "0.0.0.0")
FLASK_PORT = int(os.environ.get("PORT") or os.environ.get("FLASK_PORT", 5000))
FLASK_DEBUG = os.environ.get("FLASK_DEBUG", "false").lower() == "true"
ALLOWED_ORIGINS = os.environ.get(
    "ALLOWED_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173"
).split(",")
