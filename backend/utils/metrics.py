"""
Evaluation metrics helpers for binary Spam (1) vs Ham (0) classification.
"""

from __future__ import annotations

from typing import Any, Dict, Iterable

import numpy as np
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)


def compute_classification_metrics(
    y_true: Iterable[int],
    y_pred: Iterable[int],
    y_prob: Iterable[float] | None = None,
) -> Dict[str, Any]:
    """Compute genuine classification metrics, confusion matrix, and report."""
    y_true_arr = np.asarray(list(y_true))
    y_pred_arr = np.asarray(list(y_pred))

    cm = confusion_matrix(y_true_arr, y_pred_arr, labels=[0, 1])
    tn, fp, fn, tp = (int(cm[0, 0]), int(cm[0, 1]), int(cm[1, 0]), int(cm[1, 1]))

    report_dict = classification_report(
        y_true_arr,
        y_pred_arr,
        labels=[0, 1],
        target_names=["Ham", "Spam"],
        output_dict=True,
        zero_division=0,
    )
    report_text = classification_report(
        y_true_arr,
        y_pred_arr,
        labels=[0, 1],
        target_names=["Ham", "Spam"],
        zero_division=0,
    )

    metrics: Dict[str, Any] = {
        "accuracy": round(float(accuracy_score(y_true_arr, y_pred_arr)), 4),
        "precision_spam": round(
            float(precision_score(y_true_arr, y_pred_arr, pos_label=1, zero_division=0)), 4
        ),
        "recall_spam": round(
            float(recall_score(y_true_arr, y_pred_arr, pos_label=1, zero_division=0)), 4
        ),
        "f1_spam": round(
            float(f1_score(y_true_arr, y_pred_arr, pos_label=1, zero_division=0)), 4
        ),
        "precision_ham": round(
            float(precision_score(y_true_arr, y_pred_arr, pos_label=0, zero_division=0)), 4
        ),
        "recall_ham": round(
            float(recall_score(y_true_arr, y_pred_arr, pos_label=0, zero_division=0)), 4
        ),
        "f1_ham": round(
            float(f1_score(y_true_arr, y_pred_arr, pos_label=0, zero_division=0)), 4
        ),
        "false_positive_rate": round(fp / (fp + tn), 4) if (fp + tn) > 0 else 0.0,
        "false_negative_rate": round(fn / (fn + tp), 4) if (fn + tp) > 0 else 0.0,
        "confusion_matrix": {
            "labels": ["Ham (0)", "Spam (1)"],
            "matrix": [[tn, fp], [fn, tp]],
            "true_negatives": tn,
            "false_positives": fp,
            "false_negatives": fn,
            "true_positives": tp,
        },
        "classification_report": report_dict,
        "classification_report_text": report_text,
    }

    if y_prob is not None:
        y_prob_arr = np.asarray(list(y_prob))
        try:
            metrics["roc_auc"] = round(float(roc_auc_score(y_true_arr, y_prob_arr)), 4)
        except ValueError:
            metrics["roc_auc"] = None

    return metrics
