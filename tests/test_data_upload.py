"""Tests for health, CSV upload, invalid CSV handling, preview, and dataset selection."""


def test_health_and_docs(client):
    r_root = client.get("/")
    assert r_root.status_code == 200
    assert r_root.json()["status"] == "success"

    r_health = client.get("/health")
    assert r_health.status_code == 200
    assert r_health.json()["status"] == "healthy"

    r_docs = client.get("/docs")
    assert r_docs.status_code == 200


def test_csv_upload_preview_and_stats(client, sample_csv_bytes):
    res = client.post(
        "/api/data/upload",
        files={"file": ("steel_test.csv", sample_csv_bytes, "text/csv")},
    )
    assert res.status_code == 200
    body = res.json()
    assert body["status"] == "success"
    assert body["dataset"]["filename"] == "steel_test.csv"
    assert body["diagnostics"]["row_count_valid"] == 30 * 24 * 4

    preview = client.get("/api/data/preview?limit=10")
    assert preview.status_code == 200
    assert preview.json()["preview_count"] == 10

    stats = client.get("/api/data/stats")
    assert stats.status_code == 200
    assert stats.json()["usage_kwh_summary"]["count"] == 30 * 24 * 4


def test_invalid_csv_handling(client):
    # Non-CSV extension
    r_ext = client.post(
        "/api/data/upload",
        files={"file": ("bad.txt", b"date,Usage_kWh\n2025-01-01,10", "text/plain")},
    )
    assert r_ext.status_code == 400

    # Missing required columns
    r_cols = client.post(
        "/api/data/upload",
        files={"file": ("missing_cols.csv", b"colA,colB\n1,2\n", "text/csv")},
    )
    assert r_cols.status_code == 400
