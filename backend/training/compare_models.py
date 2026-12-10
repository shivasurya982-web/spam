"""
Compare preprocessing strategies and classification algorithms on the SpamAssassin dataset.
All comparisons use strictly the training split for CV and the held-out test split for final scoring.
"""

from __future__ import annotations

import time
from typing import Any, Dict, List

import pandas as pd
from sklearn.calibration import CalibratedClassifierCV
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedKFold, cross_validate, train_test_split
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import Pipeline
from sklearn.svm import LinearSVC

from backend.config import PROCESSED_CSV_PATH, RANDOM_STATE, TEST_SIZE
from backend.nlp.feature_extraction import build_vectorizer
from backend.nlp.preprocessing import EmailTextPreprocessor, ensure_nltk_resources
from backend.training.download_dataset import extract_and_parse_corpus
from backend.utils.metrics import compute_classification_metrics


def load_clean_dataset() -> pd.DataFrame:
    """Load processed SpamAssassin CSV, downloading and parsing if absent."""
    if not PROCESSED_CSV_PATH.exists():
        return extract_and_parse_corpus()
    return pd.read_csv(PROCESSED_CSV_PATH)


def compare_preprocessing_choices(X_train: pd.Series, y_train: pd.Series) -> List[Dict[str, Any]]:
    """
    Evaluate preprocessing configurations via 5-fold Stratified CV on the training split only
    (no test-set leakage) using a baseline MultinomialNB(alpha=0.5) + TF-IDF pipeline.
    """
    ensure_nltk_resources()
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=RANDOM_STATE)

    configs = [
        {
            "name": "Basic (Strip URLs/Numbers, Stopwords, No Stemming)",
            "key": "basic_no_indicators",
            "preserve_indicators": False,
            "remove_stopwords": True,
            "normalization": "none",
        },
        {
            "name": "Indicator-Preserving + Stopwords + Lemmatization",
            "key": "indicators_lemma",
            "preserve_indicators": True,
            "remove_stopwords": True,
            "normalization": "lemma",
        },
        {
            "name": "Indicator-Preserving + Stopwords + Porter Stemming",
            "key": "indicators_stem",
            "preserve_indicators": True,
            "remove_stopwords": True,
            "normalization": "stem",
        },
    ]

    results: List[Dict[str, Any]] = []
    for cfg in configs:
        # EmailTextPreprocessor is purely per-document (stateless across rows),
        # so transforming X_train once per config gives identical CV results 5x faster.
        preprocessor = EmailTextPreprocessor(
            preserve_indicators=cfg["preserve_indicators"],
            remove_stopwords=cfg["remove_stopwords"],
            normalization=cfg["normalization"],
        )
        X_train_clean = preprocessor.transform(X_train)
        pipe = Pipeline(
            [
                ("vectorizer", build_vectorizer(method="tfidf")),
                ("classifier", MultinomialNB(alpha=0.5)),
            ]
        )
        scores = cross_validate(
            pipe,
            X_train_clean,
            y_train,
            cv=cv,
            scoring=["accuracy", "precision", "recall", "f1"],
            n_jobs=1,
        )
        results.append(
            {
                "name": cfg["name"],
                "key": cfg["key"],
                "cv_accuracy": round(float(scores["test_accuracy"].mean()), 4),
                "cv_precision_spam": round(float(scores["test_precision"].mean()), 4),
                "cv_recall_spam": round(float(scores["test_recall"].mean()), 4),
                "cv_f1_spam": round(float(scores["test_f1"].mean()), 4),
            }
        )
    return results


def compare_classifiers(
    X_train_clean: List[str],
    X_test_clean: List[str],
    y_train: pd.Series,
    y_test: pd.Series,
    best_alpha: float = 0.1,
) -> Dict[str, Any]:
    """
    Train and evaluate MultinomialNB (TF-IDF), MultinomialNB (Count/BoW),
    Logistic Regression (TF-IDF), and Calibrated Linear SVM (TF-IDF)
    on the exact same preprocessed stratified split.
    """
    candidates = [
        (
            "multinomial_nb_tfidf",
            "Multinomial Naive Bayes (TF-IDF)",
            Pipeline(
                [
                    ("vectorizer", build_vectorizer(method="tfidf")),
                    ("classifier", MultinomialNB(alpha=best_alpha)),
                ]
            ),
        ),
        (
            "multinomial_nb_count",
            "Multinomial Naive Bayes (CountVectorizer / BoW)",
            Pipeline(
                [
                    ("vectorizer", build_vectorizer(method="count")),
                    ("classifier", MultinomialNB(alpha=1.0)),
                ]
            ),
        ),
        (
            "logistic_regression_tfidf",
            "Logistic Regression (TF-IDF)",
            Pipeline(
                [
                    ("vectorizer", build_vectorizer(method="tfidf")),
                    (
                        "classifier",
                        LogisticRegression(max_iter=1000, C=2.0, random_state=RANDOM_STATE),
                    ),
                ]
            ),
        ),
        (
            "linear_svm_tfidf",
            "Support Vector Machine - LinearSVC (TF-IDF)",
            Pipeline(
                [
                    ("vectorizer", build_vectorizer(method="tfidf")),
                    (
                        "classifier",
                        CalibratedClassifierCV(
                            LinearSVC(random_state=RANDOM_STATE), cv=3
                        ),
                    ),
                ]
            ),
        ),
    ]

    comparison_records: List[Dict[str, Any]] = []
    fitted_pipelines: Dict[str, Pipeline] = {}

    for key, display_name, pipe in candidates:
        t0 = time.perf_counter()
        pipe.fit(X_train_clean, y_train)
        train_seconds = round(time.perf_counter() - t0, 3)

        y_pred = pipe.predict(X_test_clean)
        y_prob = pipe.predict_proba(X_test_clean)[:, 1]
        metrics = compute_classification_metrics(y_test, y_pred, y_prob=y_prob)

        comparison_records.append(
            {
                "key": key,
                "name": display_name,
                "train_time_sec": train_seconds,
                "metrics": metrics,
            }
        )
        fitted_pipelines[key] = pipe

    return {"results": comparison_records, "pipelines": fitted_pipelines}


if __name__ == "__main__":
    df = load_clean_dataset()
    X_train, X_test, y_train, y_test = train_test_split(
        df["text"],
        df["label"],
        test_size=TEST_SIZE,
        random_state=RANDOM_STATE,
        stratify=df["label"],
    )

    print("Running preprocessing comparison (5-fold CV on train set)...", flush=True)
    prep_results = compare_preprocessing_choices(X_train, y_train)
    for row in prep_results:
        print(
            f"  - {row['name']}: acc={row['cv_accuracy']:.4f}, "
            f"prec={row['cv_precision_spam']:.4f}, rec={row['cv_recall_spam']:.4f}, f1={row['cv_f1_spam']:.4f}",
            flush=True,
        )

    preprocessor = EmailTextPreprocessor(
        preserve_indicators=True, remove_stopwords=True, normalization="stem"
    )
    X_train_clean = preprocessor.transform(X_train)
    X_test_clean = preprocessor.transform(X_test)

    print("\nRunning classifier comparison on held-out test set...", flush=True)
    comp = compare_classifiers(X_train_clean, X_test_clean, y_train, y_test)
    for entry in comp["results"]:
        m = entry["metrics"]
        cm = m["confusion_matrix"]
        print(
            f"  - {entry['name']}: acc={m['accuracy']:.4f}, "
            f"prec={m['precision_spam']:.4f}, rec={m['recall_spam']:.4f}, "
            f"f1={m['f1_spam']:.4f}, FP={cm['false_positives']}, FN={cm['false_negatives']}, "
            f"time={entry['train_time_sec']}s",
            flush=True,
        )
