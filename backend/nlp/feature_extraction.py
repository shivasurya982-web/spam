"""
Feature extraction builders and model-grounded token contribution analysis.
"""

from __future__ import annotations

import re
from typing import Dict, List

import numpy as np
from sklearn.feature_extraction.text import CountVectorizer, TfidfVectorizer
from sklearn.pipeline import Pipeline


TOKEN_DISPLAY_LABELS: Dict[str, str] = {
    "urltoken": "website links",
    "emailtoken": "email addresses",
    "currencytoken": "currency symbols ($/£/₹)",
    "percenttoken": "percentages (%)",
    "numbertoken": "numbers",
    "exclamationtoken": "exclamation marks (!)",
}


def build_vectorizer(
    method: str = "tfidf",
    max_features: int = 25000,
    ngram_range: tuple = (1, 2),
    min_df: int = 2,
    max_df: float = 0.95,
):
    """Create a configured TF-IDF or CountVectorizer instance."""
    common_kwargs = {
        "max_features": max_features,
        "ngram_range": ngram_range,
        "min_df": min_df,
        "max_df": max_df,
        "token_pattern": r"(?u)\b[a-z0-9_]{2,}\b",
    }
    if method == "count":
        return CountVectorizer(**common_kwargs)
    if method == "tfidf":
        return TfidfVectorizer(sublinear_tf=True, **common_kwargs)
    raise ValueError(f"Unsupported vectorizer method: {method}")


def _build_stem_to_word_map(preprocessor, raw_text: str) -> Dict[str, str]:
    """Map stemmed tokens back to readable original words from the user's email."""
    mapping: Dict[str, str] = {}
    if preprocessor is None or not raw_text:
        return mapping
    normalizer = getattr(preprocessor, "_get_normalizer", lambda: None)()
    if normalizer is None:
        return mapping
    for word in re.findall(r"[A-Za-z]{2,}", raw_text):
        lower = word.lower()
        stemmed = normalizer(lower)
        if stemmed not in mapping or len(lower) < len(mapping[stemmed]):
            mapping[stemmed] = lower
    return mapping


def _format_feature_name(feature: str, stem_map: Dict[str, str] | None = None) -> str:
    parts = feature.split()
    formatted = []
    for p in parts:
        if p in TOKEN_DISPLAY_LABELS:
            formatted.append(TOKEN_DISPLAY_LABELS[p])
        elif stem_map and p in stem_map:
            formatted.append(stem_map[p])
        else:
            formatted.append(p)
    return " ".join(formatted)


def explain_prediction_tokens(
    pipeline: Pipeline, raw_text: str, top_n: int = 8
) -> Dict[str, List[Dict[str, float]]]:
    """
    Compute per-token contributions directly from the fitted vectorizer and classifier.

    For Multinomial Naive Bayes:
        contribution_i = x_i * (log P(token_i | Spam) - log P(token_i | Ham))
    For linear classifiers (LogisticRegression / LinearSVC):
        contribution_i = x_i * coef_i

    Returns lists of the strongest spam-pushing and ham-pushing terms present
    in the input email. Never fabricates scores.
    """
    preprocessor = pipeline.named_steps.get("preprocessor")
    vectorizer = pipeline.named_steps.get("vectorizer")
    classifier = pipeline.named_steps.get("classifier")

    if vectorizer is None or classifier is None:
        return {"spam_indicators": [], "ham_indicators": []}

    transformed_text = (
        preprocessor.transform([raw_text]) if preprocessor is not None else [raw_text]
    )
    feature_vector = vectorizer.transform(transformed_text)
    feature_names = vectorizer.get_feature_names_out()

    nonzero_indices = feature_vector.nonzero()[1]
    if len(nonzero_indices) == 0:
        return {"spam_indicators": [], "ham_indicators": []}

    # Determine per-feature log-odds or linear weight vector
    if hasattr(classifier, "feature_log_prob_"):
        # MultinomialNB / ComplementNB: shape (2, n_features)
        weights = classifier.feature_log_prob_[1] - classifier.feature_log_prob_[0]
    elif hasattr(classifier, "coef_"):
        weights = classifier.coef_[0]
    else:
        return {"spam_indicators": [], "ham_indicators": []}

    contributions = []
    stem_map = _build_stem_to_word_map(preprocessor, raw_text)
    data_row = feature_vector.toarray()[0]
    for idx in nonzero_indices:
        tfidf_val = float(data_row[idx])
        weight = float(weights[idx])
        impact = tfidf_val * weight
        contributions.append(
            {
                "term": _format_feature_name(str(feature_names[idx]), stem_map),
                "raw_feature": str(feature_names[idx]),
                "tfidf_weight": round(tfidf_val, 4),
                "model_log_odds": round(weight, 4),
                "impact_score": round(impact, 4),
            }
        )

    spam_indicators = sorted(
        [c for c in contributions if c["impact_score"] > 0],
        key=lambda item: item["impact_score"],
        reverse=True,
    )[:top_n]
    ham_indicators = sorted(
        [c for c in contributions if c["impact_score"] < 0],
        key=lambda item: item["impact_score"],
    )[:top_n]

    return {
        "spam_indicators": spam_indicators,
        "ham_indicators": ham_indicators,
    }
