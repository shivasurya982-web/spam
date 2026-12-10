"""
End-to-end training script for the Spam Email Classifier.

1. Loads (or downloads & cleans) the Apache SpamAssassin Public Corpus.
2. Creates a stratified 80/20 train/test split with zero leakage.
3. Tunes Multinomial Naive Bayes Laplace smoothing alpha via 5-fold CV on train set.
4. Compares preprocessing configurations and multiple classifiers (MNB TF-IDF,
   MNB CountVectorizer, Logistic Regression, Linear SVM).
5. Saves a unified scikit-learn Pipeline (preprocessor -> vectorizer -> classifier)
   to backend/models/spam_classifier.joblib and writes genuine evaluation metrics & plots.
"""

from __future__ import annotations

from datetime import datetime, timezone
import json
from typing import Any, Dict, List

import joblib
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import seaborn as sns
from sklearn.model_selection import StratifiedKFold, cross_val_score, train_test_split
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import Pipeline

from backend.config import (
    CHARTS_DIR,
    METRICS_JSON_PATH,
    MODEL_ARTIFACT_PATH,
    MODELS_DIR,
    RANDOM_STATE,
    SPAMASSASSIN_ARCHIVES,
    SPAMASSASSIN_BASE_URL,
    TEST_SIZE,
)
from backend.nlp.feature_extraction import build_vectorizer
from backend.nlp.preprocessing import EmailTextPreprocessor, ensure_nltk_resources
from backend.training.compare_models import (
    compare_classifiers,
    compare_preprocessing_choices,
    load_clean_dataset,
)
from backend.utils.metrics import compute_classification_metrics


def tune_multinomial_nb_alpha(X_train_clean: List[str], y_train) -> Dict[str, Any]:
    """Select Laplace smoothing alpha for MultinomialNB using 5-fold CV on train set."""
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=RANDOM_STATE)
    alphas = [0.05, 0.1, 0.25, 0.5, 1.0]
    scores_by_alpha = []

    for alpha in alphas:
        pipe = Pipeline(
            [
                ("vectorizer", build_vectorizer(method="tfidf")),
                ("classifier", MultinomialNB(alpha=alpha)),
            ]
        )
        f1_scores = cross_val_score(
            pipe, X_train_clean, y_train, cv=cv, scoring="f1", n_jobs=1
        )
        scores_by_alpha.append(
            {"alpha": alpha, "mean_cv_f1": round(float(f1_scores.mean()), 4)}
        )

    best_entry = max(scores_by_alpha, key=lambda item: item["mean_cv_f1"])
    return {"best_alpha": best_entry["alpha"], "alpha_search": scores_by_alpha}


def generate_evaluation_charts(
    dataset_stats: Dict[str, Any],
    final_metrics: Dict[str, Any],
    comparison_results: list,
) -> None:
    """Save Matplotlib/Seaborn evaluation visualizations to docs/screenshots/."""
    CHARTS_DIR.mkdir(parents=True, exist_ok=True)
    sns.set_theme(style="darkgrid")

    # 1. Class distribution bar chart
    fig, ax = plt.subplots(figsize=(6.5, 4.2))
    labels = ["Ham (Legitimate)", "Spam"]
    counts = [dataset_stats["ham_count"], dataset_stats["spam_count"]]
    colors = ["#10b981", "#ef4444"]
    bars = ax.bar(labels, counts, color=colors, width=0.5)
    ax.set_title("SpamAssassin Dataset Class Distribution", fontsize=13, fontweight="bold")
    ax.set_ylabel("Number of Clean Emails")
    for bar, count in zip(bars, counts):
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + max(counts) * 0.015,
            f"{count:,}",
            ha="center",
            fontweight="bold",
        )
    plt.tight_layout()
    plt.savefig(CHARTS_DIR / "class_distribution.png", dpi=150)
    plt.close(fig)

    # 2. Confusion matrix heatmap for selected model
    cm_matrix = np.array(final_metrics["confusion_matrix"]["matrix"])
    fig, ax = plt.subplots(figsize=(6, 5))
    sns.heatmap(
        cm_matrix,
        annot=True,
        fmt="d",
        cmap="Blues",
        xticklabels=["Predicted Ham", "Predicted Spam"],
        yticklabels=["Actual Ham", "Actual Spam"],
        ax=ax,
    )
    ax.set_title("Confusion Matrix (Test Split)", fontsize=13, fontweight="bold")
    plt.tight_layout()
    plt.savefig(CHARTS_DIR / "confusion_matrix.png", dpi=150)
    plt.close(fig)

    # 3. Model comparison chart
    model_names = [entry["name"].replace(" - ", "\n") for entry in comparison_results]
    accuracies = [entry["metrics"]["accuracy"] * 100 for entry in comparison_results]
    precisions = [entry["metrics"]["precision_spam"] * 100 for entry in comparison_results]
    recalls = [entry["metrics"]["recall_spam"] * 100 for entry in comparison_results]
    f1s = [entry["metrics"]["f1_spam"] * 100 for entry in comparison_results]

    x = np.arange(len(model_names))
    width = 0.2
    fig, ax = plt.subplots(figsize=(10, 5.2))
    ax.bar(x - 1.5 * width, accuracies, width, label="Accuracy (%)", color="#38bdf8")
    ax.bar(x - 0.5 * width, precisions, width, label="Spam Precision (%)", color="#a855f7")
    ax.bar(x + 0.5 * width, recalls, width, label="Spam Recall (%)", color="#f59e0b")
    ax.bar(x + 1.5 * width, f1s, width, label="Spam F1 (%)", color="#10b981")

    ax.set_ylim(85, 101)
    ax.set_xticks(x)
    ax.set_xticklabels(model_names, fontsize=9)
    ax.set_ylabel("Score (%)")
    ax.set_title(
        "Model Performance Comparison on Held-Out Test Set",
        fontsize=13,
        fontweight="bold",
    )
    ax.legend(loc="lower right")
    plt.tight_layout()
    plt.savefig(CHARTS_DIR / "model_comparison.png", dpi=150)
    plt.close(fig)


def run_training() -> Dict[str, Any]:
    """Execute complete training, evaluation, chart generation, and artifact export."""
    ensure_nltk_resources()
    MODELS_DIR.mkdir(parents=True, exist_ok=True)

    df = load_clean_dataset()
    total_emails = int(len(df))
    ham_count = int((df["label"] == 0).sum())
    spam_count = int((df["label"] == 1).sum())
    category_counts = {str(k): int(v) for k, v in df["category"].value_counts().items()}

    X_train, X_test, y_train, y_test = train_test_split(
        df["text"],
        df["label"],
        test_size=TEST_SIZE,
        random_state=RANDOM_STATE,
        stratify=df["label"],
    )

    print("1/5 Comparing preprocessing strategies on training split (5-fold CV)...", flush=True)
    preprocessing_comparison = compare_preprocessing_choices(X_train, y_train)

    print("2/5 Preprocessing train and test splits with selected NLP pipeline...", flush=True)
    preprocessor = EmailTextPreprocessor(
        preserve_indicators=True,
        remove_stopwords=True,
        normalization="stem",
    )
    X_train_clean = preprocessor.transform(X_train)
    X_test_clean = preprocessor.transform(X_test)

    print("3/5 Tuning Multinomial Naive Bayes Laplace smoothing alpha (5-fold CV)...", flush=True)
    alpha_tuning = tune_multinomial_nb_alpha(X_train_clean, y_train)
    best_alpha = alpha_tuning["best_alpha"]
    print(f"    Selected MultinomialNB alpha = {best_alpha}", flush=True)

    print("4/5 Comparing MultinomialNB, Logistic Regression, and Linear SVM...", flush=True)
    comparison = compare_classifiers(
        X_train_clean, X_test_clean, y_train, y_test, best_alpha=best_alpha
    )
    comparison_results = comparison["results"]

    # Build and fit unified end-to-end scikit-learn Pipeline so inference
    # applies exact preprocessing + TF-IDF + MultinomialNB automatically.
    selected_key = "multinomial_nb_tfidf"
    selected_record = next(r for r in comparison_results if r["key"] == selected_key)

    full_pipeline = Pipeline(
        [
            (
                "preprocessor",
                EmailTextPreprocessor(
                    preserve_indicators=True,
                    remove_stopwords=True,
                    normalization="stem",
                ),
            ),
            ("vectorizer", build_vectorizer(method="tfidf")),
            ("classifier", MultinomialNB(alpha=best_alpha)),
        ]
    )
    full_pipeline.fit(X_train, y_train)
    y_pred_verify = full_pipeline.predict(X_test)
    y_prob_verify = full_pipeline.predict_proba(X_test)[:, 1]
    verified_metrics = compute_classification_metrics(y_test, y_pred_verify, y_prob=y_prob_verify)

    vocab_size = int(len(full_pipeline.named_steps["vectorizer"].vocabulary_))
    joblib.dump(full_pipeline, MODEL_ARTIFACT_PATH)
    print(f"5/5 Saved unified trained pipeline to {MODEL_ARTIFACT_PATH}", flush=True)

    dataset_stats = {
        "name": "Apache SpamAssassin Public Corpus",
        "source_url": SPAMASSASSIN_BASE_URL,
        "content_type": "Real RFC 2822 emails (Subject + decoded Body)",
        "archives": [a["filename"] for a in SPAMASSASSIN_ARCHIVES],
        "total_clean_emails": total_emails,
        "train_size": int(len(X_train)),
        "test_size": int(len(X_test)),
        "split_ratio": f"{int((1 - TEST_SIZE) * 100)}/{int(TEST_SIZE * 100)} stratified",
        "ham_count": ham_count,
        "spam_count": spam_count,
        "ham_percentage": round((ham_count / total_emails) * 100, 2),
        "spam_percentage": round((spam_count / total_emails) * 100, 2),
        "category_breakdown": category_counts,
    }

    generate_evaluation_charts(
        dataset_stats=dataset_stats,
        final_metrics=verified_metrics,
        comparison_results=comparison_results,
    )

    payload: Dict[str, Any] = {
        "trained_at_utc": datetime.now(timezone.utc).isoformat(),
        "selected_model": {
            "key": selected_key,
            "name": selected_record["name"],
            "algorithm": "MultinomialNB",
            "alpha": best_alpha,
            "vectorizer": "TfidfVectorizer(ngram_range=(1, 2), max_features=25000, sublinear_tf=True)",
            "preprocessing": "Lowercase, indicator-preserving tokens (URL/email/currency/percent/number/exclamation), curated NLTK stopwords, Porter stemming",
            "vocabulary_size": vocab_size,
            "train_time_sec": selected_record["train_time_sec"],
        },
        "dataset": dataset_stats,
        "alpha_tuning": alpha_tuning,
        "preprocessing_comparison": preprocessing_comparison,
        "metrics": verified_metrics,
        "model_comparison": [
            {
                "key": entry["key"],
                "name": entry["name"],
                "train_time_sec": entry["train_time_sec"],
                "accuracy": entry["metrics"]["accuracy"],
                "precision_spam": entry["metrics"]["precision_spam"],
                "recall_spam": entry["metrics"]["recall_spam"],
                "f1_spam": entry["metrics"]["f1_spam"],
                "precision_ham": entry["metrics"]["precision_ham"],
                "recall_ham": entry["metrics"]["recall_ham"],
                "false_positive_rate": entry["metrics"]["false_positive_rate"],
                "false_positives": entry["metrics"]["confusion_matrix"]["false_positives"],
                "false_negatives": entry["metrics"]["confusion_matrix"]["false_negatives"],
                "roc_auc": entry["metrics"].get("roc_auc"),
            }
            for entry in comparison_results
        ],
    }

    with open(METRICS_JSON_PATH, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)

    print(f"Saved evaluation report to {METRICS_JSON_PATH}", flush=True)
    print("\n=== Selected Model Test Evaluation (Multinomial Naive Bayes + TF-IDF) ===")
    print(f"Accuracy       : {verified_metrics['accuracy']:.4f}")
    print(f"Spam Precision : {verified_metrics['precision_spam']:.4f}")
    print(f"Spam Recall    : {verified_metrics['recall_spam']:.4f}")
    print(f"Spam F1-Score  : {verified_metrics['f1_spam']:.4f}")
    print(f"ROC-AUC        : {verified_metrics.get('roc_auc')}")
    print(
        f"Confusion Matrix (Ham=0, Spam=1): {verified_metrics['confusion_matrix']['matrix']}"
    )
    print("\nClassification Report:\n" + verified_metrics["classification_report_text"])

    return payload


if __name__ == "__main__":
    run_training()
