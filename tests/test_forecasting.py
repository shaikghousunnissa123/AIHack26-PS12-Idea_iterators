"""Tests for hourly and daily forecasting and evaluation metrics."""


def test_hourly_and_daily_forecasting(client, sample_csv_bytes):
    client.post("/api/data/upload", files={"file": ("forecast.csv", sample_csv_bytes, "text/csv")})

    # Hourly train + predict
    tr_h = client.post("/api/forecasting/train", json={"granularity": "hourly"})
    assert tr_h.status_code == 200
    tr_h_body = tr_h.json()
    assert tr_h_body["status"] == "trained"
    assert tr_h_body["metrics"]["mae"] >= 0
    assert tr_h_body["metrics"]["rmse"] >= 0

    pr_h = client.post("/api/forecasting/predict", json={"granularity": "hourly", "horizon": 12})
    assert pr_h.status_code == 200
    assert len(pr_h.json()["predictions"]) == 12
    assert pr_h.json()["processing_time_ms"] < 60000

    # Daily train + predict
    tr_d = client.post("/api/forecasting/train", json={"granularity": "daily"})
    assert tr_d.status_code == 200
    pr_d = client.get("/api/forecasting/predict?granularity=daily&horizon=5")
    assert pr_d.status_code == 200
    assert len(pr_d.json()["predictions"]) == 5
