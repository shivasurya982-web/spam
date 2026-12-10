"""Integration tests for the trained joblib pipeline and genuine model evaluation."""

import json
import joblib
import pytest

from backend.config import METRICS_JSON_PATH, MODEL_ARTIFACT_PATH
from backend.nlp.feature_extraction import explain_prediction_tokens


@pytest.fixture(scope="module")
def trained_pipeline():
    assert MODEL_ARTIFACT_PATH.exists(), (
        f"Missing trained model at {MODEL_ARTIFACT_PATH}. Run `python -m backend.training.train` first."
    )
    return joblib.load(MODEL_ARTIFACT_PATH)


def test_model_loads_and_has_pipeline_steps(trained_pipeline):
    assert "preprocessor" in trained_pipeline.named_steps
    assert "vectorizer" in trained_pipeline.named_steps
    assert "classifier" in trained_pipeline.named_steps


def test_predicts_promotional_spam_and_suspicious_phishing(trained_pipeline):
    spam_email = (
        "Subject: URGENT! Claim your $5,000 cash prize NOW!!!\n"
        "Congratulations winner! Click http://free-cash-offer.example.com immediately "
        "to claim 100% FREE money and guaranteed credit approval! Act now!"
    )
    pred = int(trained_pipeline.predict([spam_email])[0])
    probs = trained_pipeline.predict_proba([spam_email])[0]
    assert pred == 1
    assert probs[1] > 0.5
    assert pytest.approx(probs[0] + probs[1], abs=1e-5) == 1.0


def test_predicts_normal_legitimate_email_as_ham(trained_pipeline):
    ham_email = (
        "Subject: Re: Python dependency update in pull request #42\n"
        "Hi Sarah,\n"
        "I reviewed your commit on the preprocessing module and left two minor comments "
        "about unit test fixtures. Let's sync during tomorrow's standup.\n"
        "Thanks,\nDavid"
    )
    pred = int(trained_pipeline.predict([ham_email])[0])
    probs = trained_pipeline.predict_proba([ham_email])[0]
    assert pred == 0
    assert probs[0] > 0.5


def test_token_explanation_returns_real_indicators(trained_pipeline):
    sample = "Subject: Free $1000 cash offer\nClick http://promo.example.com now!"
    explanation = explain_prediction_tokens(trained_pipeline, sample, top_n=5)
    assert "spam_indicators" in explanation
    assert "ham_indicators" in explanation
    assert len(explanation["spam_indicators"]) > 0


def test_metrics_json_is_present_and_genuine():
    assert METRICS_JSON_PATH.exists(), "Missing evaluation_metrics.json"
    with open(METRICS_JSON_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)
    assert data["dataset"]["total_clean_emails"] > 1000
    assert 0.8 <= data["metrics"]["accuracy"] <= 1.0
    assert len(data["model_comparison"]) >= 3
