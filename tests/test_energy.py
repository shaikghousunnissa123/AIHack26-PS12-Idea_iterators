"""Tests for Energy Monitoring and Simulated Live Data endpoints."""


def test_energy_summary_series_and_simulation(client, sample_csv_bytes):
    up = client.post("/api/data/upload", files={"file": ("energy.csv", sample_csv_bytes, "text/csv")})
    assert up.status_code == 200

    summary = client.get("/api/energy/summary")
    assert summary.status_code == 200
    s_data = summary.json()
    assert s_data["total_kwh"] > 0
    assert s_data["is_live_meter_connected"] is False

    hourly = client.get("/api/energy/series?granularity=hourly&limit=1000")
    assert hourly.status_code == 200
    assert hourly.json()["count"] == 30 * 24

    daily = client.get("/api/energy/series?granularity=daily")
    assert daily.status_code == 200
    assert daily.json()["count"] == 30

    sim = client.post("/api/energy/simulated", json={})
    assert sim.status_code == 200
    assert sim.json()["is_simulated"] is True
    assert sim.json()["usage_kwh"] >= 0
