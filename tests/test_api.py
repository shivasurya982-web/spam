"""API integration tests for Flask REST endpoints."""

import pytest

from backend.app import create_app


@pytest.fixture(scope="module")
def client():
    app = create_app()
    app.config["TESTING"] = True
    with app.test_client() as test_client:
        yield test_client


def test_health_endpoint(client):
    res = client.get("/api/health")
    assert res.status_code == 200
    data = res.get_json()
    assert data["status"] == "healthy"
    assert data["model_loaded"] is True
    assert data["metrics_loaded"] is True


def test_predict_spam_email(client):
    res = client.post(
        "/api/predict",
        json={
            "subject": "WINNER!! Claim $2,500 Cash Bonus Today",
            "body": "Click http://claim-bonus-now.example.com for FREE cash! Limited time offer!!!",
        },
    )
    assert res.status_code == 200
    data = res.get_json()
    assert data["prediction"] == "spam"
    assert data["is_spam"] is True
    assert 0.5 < data["probabilities"]["spam"] <= 1.0
    assert "text_stats" in data
    assert data["text_stats"]["url_count"] == 1
    assert data["text_stats"]["currency_symbol_count"] == 1


def test_predict_legitimate_email(client):
    res = client.post(
        "/api/predict",
        json={
            "subject": "Quarterly budget spreadsheet attached",
            "body": "Hi Priya, please check the updated Q3 engineering budget notes before Friday's review.",
        },
    )
    assert res.status_code == 200
    data = res.get_json()
    assert data["prediction"] == "ham"
    assert data["is_spam"] is False
    assert data["probabilities"]["ham"] > 0.5


def test_predict_handles_long_valid_email(client):
    long_body = ("Please review the attached software architecture document. " * 250).strip()
    res = client.post("/api/predict", json={"subject": "Architecture docs", "body": long_body})
    assert res.status_code == 200
    data = res.get_json()
    assert data["prediction"] in ("ham", "spam")


def test_predict_rejects_empty_input(client):
    res = client.post("/api/predict", json={"subject": "  ", "body": ""})
    assert res.status_code == 400
    assert "error" in res.get_json()


def test_predict_rejects_oversized_input(client):
    huge_text = "a" * 50050
    res = client.post("/api/predict", json={"text": huge_text})
    assert res.status_code == 400
    assert "exceeds" in res.get_json()["error"].lower()


def test_predict_rejects_invalid_json_and_types(client):
    res_bad_json = client.post("/api/predict", data="not json", content_type="application/json")
    assert res_bad_json.status_code == 400

    res_bad_type = client.post("/api/predict", json={"subject": 12345, "body": "hello"})
    assert res_bad_type.status_code == 400


def test_metrics_and_model_info_endpoints(client):
    metrics_res = client.get("/api/metrics")
    assert metrics_res.status_code == 200
    metrics_data = metrics_res.get_json()
    assert "metrics" in metrics_data
    assert "confusion_matrix" in metrics_data["metrics"]

    info_res = client.get("/api/model-info")
    assert info_res.status_code == 200
    info_data = info_res.get_json()
    assert info_data["selected_model"]["algorithm"] == "MultinomialNB"


def test_unknown_route_and_wrong_method(client):
    assert client.get("/api/nonexistent").status_code == 404
    assert client.get("/api/predict").status_code == 405


def test_root_serves_frontend_when_dist_exists(client):
    res = client.get("/")
    assert res.status_code == 200
    assert b"<!doctype html>" in res.data.lower()


def test_predict_eml_upload_endpoint(client):
    import io

    raw_eml = (
        b"From: alerts@company.com\r\n"
        b"Subject: Server maintenance window\r\n"
        b"Content-Type: text/plain; charset=utf-8\r\n\r\n"
        b"Hi team, scheduled database maintenance begins at 11 PM tonight.\r\n"
    )
    res = client.post(
        "/api/predict-eml",
        data={"file": (io.BytesIO(raw_eml), "notice.eml")},
        content_type="multipart/form-data",
    )
    assert res.status_code == 200
    data = res.get_json()
    assert data["prediction"] == "ham"
    assert data["subject"] == "Server maintenance window"
