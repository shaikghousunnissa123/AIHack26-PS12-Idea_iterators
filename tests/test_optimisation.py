"""Tests for tariff-aware load optimisation, savings, CO2, settings, and reports."""


def test_optimisation_savings_co2_settings_and_reports(client, sample_csv_bytes):
    client.post("/api/data/upload", files={"file": ("opt.csv", sample_csv_bytes, "text/csv")})

    # Optimisation respecting constraints
    opt = client.post("/api/optimisation/run", json={"max_shiftable_pct": 25.0, "min_hourly_load_kwh": 10.0})
    assert opt.status_code == 200
    opt_body = opt.json()
    assert opt_body["optimised_cost_inr"] <= opt_body["original_cost_inr"]
    assert opt_body["energy_shifted_kwh"] >= 0
    for row in opt_body["schedule"]:
        assert row["optimised_kwh"] >= 10.0 - 1e-6 or row["usage_kwh"] < 10.0

    # Savings & CO2
    sav = client.get("/api/optimisation/savings")
    assert sav.status_code == 200
    assert sav.json()["estimated_savings_inr"] == opt_body["estimated_savings_inr"]

    co2 = client.get("/api/optimisation/emissions")
    assert co2.status_code == 200
    assert co2.json()["co2_reduction_from_load_shift_kg"] == 0.0

    # Settings get & update
    s_get = client.get("/api/settings")
    assert s_get.status_code == 200
    cfg = s_get.json()
    cfg["emission_factor_kg_per_kwh"] = 0.75
    s_put = client.put("/api/settings", json=cfg)
    assert s_put.status_code == 200
    assert s_put.json()["settings"]["emission_factor_kg_per_kwh"] == 0.75

    # Reports JSON & CSV
    rep_json = client.get("/api/reports/summary")
    assert rep_json.status_code == 200
    assert "co2_summary" in rep_json.json()

    rep_csv = client.get("/api/reports/export?format=csv")
    assert rep_csv.status_code == 200
    assert "text/csv" in rep_csv.headers["content-type"]
