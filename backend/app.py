"""
Flask REST API for the Spam Email Classifier application.

Exposes:
- GET  /api/health
- POST /api/predict
- POST /api/predict-eml
- GET  /api/metrics
- GET  /api/model-info
"""

from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import Any, Dict, Optional

from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS
import joblib

from backend.config import (
    ALLOWED_ORIGINS,
    FLASK_DEBUG,
    FLASK_HOST,
    FLASK_PORT,
    FRONTEND_DIST_DIR,
    MAX_EMAIL_CHARS,
    METRICS_JSON_PATH,
    MODEL_ARTIFACT_PATH,
)
from backend.nlp.feature_extraction import explain_prediction_tokens
from backend.nlp.preprocessing import (
    combine_subject_and_body,
    ensure_nltk_resources,
    extract_text_signals,
)
from backend.utils.email_parser import extract_email_envelope
from backend.utils.validation import ValidationError, validate_email_payload

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger("spam_classifier_api")


def _load_pipeline(model_path: Path):
    if not model_path.exists():
        logger.warning("Model file not found at %s", model_path)
        return None
    ensure_nltk_resources()
    return joblib.load(model_path)


def _load_metrics(metrics_path: Path) -> Optional[Dict[str, Any]]:
    if not metrics_path.exists():
        logger.warning("Metrics JSON not found at %s", metrics_path)
        return None
    with open(metrics_path, "r", encoding="utf-8") as f:
        return json.load(f)


def _build_explanation(
    is_spam: bool,
    spam_prob: float,
    indicators: Dict[str, list],
) -> str:
    """Create a clear, plain-English explanation grounded in the model's detected signals."""
    top_spam = list(
        dict.fromkeys(item["term"] for item in indicators.get("spam_indicators", [])[:5])
    )
    top_ham = list(
        dict.fromkeys(item["term"] for item in indicators.get("ham_indicators", [])[:5])
    )

    if is_spam:
        base = (
            f"Flagged as Spam ({spam_prob * 100:.1f}% likelihood) because this email contains "
            f"wording and patterns commonly seen in spam messages."
        )
        if top_spam:
            base += f" Key reasons detected: {', '.join(top_spam)}."
        return base

    ham_prob = 1.0 - spam_prob
    base = (
        f"Marked as Safe / Not Spam ({ham_prob * 100:.1f}% likelihood) because the wording "
        f"matches normal, legitimate emails without strong spam patterns."
    )
    if top_ham:
        base += f" Helpful safe words found: {', '.join(top_ham)}."
    return base


def _classify_email(pipeline, subject: str, body: str, combined_text: str) -> Dict[str, Any]:
    """Run prediction, probability estimation, and plain-English explanation."""
    pred_class = int(pipeline.predict([combined_text])[0])
    proba = pipeline.predict_proba([combined_text])[0]
    ham_prob = round(float(proba[0]), 4)
    spam_prob = round(float(proba[1]), 4)
    is_spam = pred_class == 1
    confidence = spam_prob if is_spam else ham_prob

    indicators = explain_prediction_tokens(pipeline, combined_text, top_n=8)
    text_stats = extract_text_signals(combined_text)
    explanation = _build_explanation(is_spam, spam_prob, indicators)

    return {
        "prediction": "spam" if is_spam else "ham",
        "label": "Spam" if is_spam else "Not Spam (Safe)",
        "is_spam": is_spam,
        "confidence": confidence,
        "probabilities": {
            "ham": ham_prob,
            "spam": spam_prob,
        },
        "explanation": explanation,
        "indicators": indicators,
        "text_stats": text_stats,
        "input_summary": {
            "has_subject": bool(subject),
            "has_body": bool(body),
        },
    }


def create_app(
    model_path: Path = MODEL_ARTIFACT_PATH,
    metrics_path: Path = METRICS_JSON_PATH,
    frontend_dist: Path = FRONTEND_DIST_DIR,
) -> Flask:
    """Application factory for creating and configuring the Flask API."""
    app = Flask(__name__, static_folder=None)
    CORS(app, resources={r"/api/*": {"origins": ALLOWED_ORIGINS}})

    app.config["MODEL_PATH"] = model_path
    app.config["METRICS_PATH"] = metrics_path
    app.config["PIPELINE"] = _load_pipeline(model_path)
    app.config["EVAL_METRICS"] = _load_metrics(metrics_path)

    @app.get("/api/health")
    def health():
        pipeline_ready = app.config["PIPELINE"] is not None
        metrics_ready = app.config["EVAL_METRICS"] is not None
        status_code = 200 if pipeline_ready else 503
        return (
            jsonify(
                {
                    "status": "healthy" if pipeline_ready else "degraded",
                    "service": "Spam Email Classifier API",
                    "model_loaded": pipeline_ready,
                    "metrics_loaded": metrics_ready,
                }
            ),
            status_code,
        )

    @app.post("/api/predict")
    def predict():
        pipeline = app.config.get("PIPELINE")
        if pipeline is None:
            return (
                jsonify(
                    {
                        "error": "Model is not loaded. Run training first (`python -m backend.training.train`)."
                    }
                ),
                503,
            )

        payload = request.get_json(silent=True)
        if payload is None:
            return jsonify({"error": "Invalid or missing JSON payload."}), 400

        try:
            subject, body, combined_text = validate_email_payload(payload)
        except ValidationError as exc:
            return jsonify({"error": str(exc)}), 400

        try:
            result = _classify_email(pipeline, subject, body, combined_text)
            return jsonify(result), 200
        except Exception as exc:
            logger.exception("Prediction failed: %s", exc)
            return jsonify({"error": "Internal prediction error."}), 500

    @app.post("/api/predict-eml")
    def predict_eml():
        pipeline = app.config.get("PIPELINE")
        if pipeline is None:
            return jsonify({"error": "Model is not loaded."}), 503

        uploaded = request.files.get("file")
        if uploaded is None or not uploaded.filename:
            return jsonify({"error": "Please select an .eml email file to check."}), 400

        raw_bytes = uploaded.read(MAX_EMAIL_CHARS * 4)
        if not raw_bytes:
            return jsonify({"error": "The uploaded file is empty."}), 400

        envelope = extract_email_envelope(raw_bytes)
        subject = envelope.get("subject", "")
        body = envelope.get("body", "")
        combined = combine_subject_and_body(subject, body)[:MAX_EMAIL_CHARS]
        if len(combined.strip()) < 3:
            return jsonify({"error": "No readable email text found inside this file."}), 400

        result = _classify_email(pipeline, subject, body, combined)
        result["subject"] = subject
        result["body"] = body
        result["sender"] = envelope.get("sender", "")
        return jsonify(result), 200

    @app.get("/api/metrics")
    def get_metrics():
        eval_data = app.config.get("EVAL_METRICS")
        if eval_data is None:
            return (
                jsonify(
                    {
                        "error": "Evaluation metrics not found. Run `python -m backend.training.train`."
                    }
                ),
                404,
            )
        return jsonify(eval_data), 200

    @app.get("/api/model-info")
    def get_model_info():
        eval_data = app.config.get("EVAL_METRICS")
        if eval_data is None:
            return (
                jsonify(
                    {
                        "error": "Model metadata not found. Run `python -m backend.training.train`."
                    }
                ),
                404,
            )
        return (
            jsonify(
                {
                    "selected_model": eval_data.get("selected_model"),
                    "dataset": eval_data.get("dataset"),
                    "trained_at_utc": eval_data.get("trained_at_utc"),
                    "alpha_tuning": eval_data.get("alpha_tuning"),
                    "preprocessing_comparison": eval_data.get("preprocessing_comparison"),
                }
            ),
            200,
        )

    @app.get("/")
    def serve_index():
        index_file = frontend_dist / "index.html"
        if index_file.is_file():
            return send_from_directory(frontend_dist, "index.html")
        return jsonify({"error": "Frontend build not found."}), 404

    @app.get("/assets/<path:filename>")
    def serve_assets(filename: str):
        assets_dir = frontend_dist / "assets"
        if assets_dir.is_dir():
            return send_from_directory(assets_dir, filename)
        return jsonify({"error": "Asset not found."}), 404

    @app.get("/logo.svg")
    def serve_logo():
        if (frontend_dist / "logo.svg").is_file():
            return send_from_directory(frontend_dist, "logo.svg")
        return jsonify({"error": "Logo not found."}), 404

    @app.errorhandler(404)
    def not_found(_err):
        if not request.path.startswith("/api/"):
            index_file = frontend_dist / "index.html"
            if index_file.is_file():
                return send_from_directory(frontend_dist, "index.html")
        return jsonify({"error": "Endpoint not found."}), 404

    @app.errorhandler(405)
    def method_not_allowed(_err):
        return jsonify({"error": "HTTP method not allowed."}), 405

    return app


app = create_app()

if __name__ == "__main__":
    app.run(host=FLASK_HOST, port=FLASK_PORT, debug=FLASK_DEBUG)
