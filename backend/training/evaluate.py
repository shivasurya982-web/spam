"""
Standalone evaluation script that loads the persisted joblib pipeline and verifies
its test-set performance on the SpamAssassin stratified test split.
"""

from __future__ import annotations

import joblib
from sklearn.model_selection import train_test_split

from backend.config import MODEL_ARTIFACT_PATH, RANDOM_STATE, TEST_SIZE
from backend.training.compare_models import load_clean_dataset
from backend.utils.metrics import compute_classification_metrics


def evaluate_saved_model() -> dict:
    """Load saved pipeline and compute test metrics directly from model inference."""
    if not MODEL_ARTIFACT_PATH.exists():
        raise FileNotFoundError(
            f"Trained model not found at {MODEL_ARTIFACT_PATH}. Run `python -m backend.training.train` first."
        )

    pipeline = joblib.load(MODEL_ARTIFACT_PATH)
    df = load_clean_dataset()

    _, X_test, _, y_test = train_test_split(
        df["text"],
        df["label"],
        test_size=TEST_SIZE,
        random_state=RANDOM_STATE,
        stratify=df["label"],
    )

    y_pred = pipeline.predict(X_test)
    y_prob = pipeline.predict_proba(X_test)[:, 1]
    metrics = compute_classification_metrics(y_test, y_pred, y_prob=y_prob)

    print("=== Verified Saved Model Evaluation ===")
    print(f"Model file     : {MODEL_ARTIFACT_PATH}")
    print(f"Test samples   : {len(X_test):,}")
    print(f"Accuracy       : {metrics['accuracy']:.4f}")
    print(f"Spam Precision : {metrics['precision_spam']:.4f}")
    print(f"Spam Recall    : {metrics['recall_spam']:.4f}")
    print(f"Spam F1-Score  : {metrics['f1_spam']:.4f}")
    print(f"False Positives: {metrics['confusion_matrix']['false_positives']}")
    print(f"False Negatives: {metrics['confusion_matrix']['false_negatives']}")
    print("\nClassification Report:\n" + metrics["classification_report_text"])
    return metrics


if __name__ == "__main__":
    evaluate_saved_model()
