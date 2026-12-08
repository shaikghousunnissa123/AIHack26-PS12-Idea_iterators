"""Tests for Isolation Forest anomaly detection and explainability."""


def test_anomaly_detection(client, sample_csv_bytes):
    client.post("/api/data/upload", files={"file": ("anom.csv", sample_csv_bytes, "text/csv")})

    res = client.post("/api/anomalies/detect", json={"sensitivity": 0.05, "granularity": "hourly"})
    assert res.status_code == 200
    body = res.json()
    assert body["model_name"] == "IsolationForest (CPU)"
    assert body["anomaly_count"] > 0
    first = body["anomalies"][0]
    assert "explanation" in first
    assert "contributing_variables" in first
    assert first["severity"] in {"low", "medium", "high"}
