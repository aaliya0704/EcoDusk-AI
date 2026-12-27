"""Checks that the dashboard's fallback demo data matches the backend."""

from fastapi.testclient import TestClient

import demo_data
import main
from finops_engine import FinOpsEngine

client = TestClient(main.app)


def test_fallback_recommendations_match_the_engine():
    expected = FinOpsEngine().analyze_resources()
    assert demo_data.FALLBACK_RECOMMENDATIONS["recommendations"] == expected


def test_fallback_totals_match_the_backend_endpoint():
    body = client.get("/api/v1/recommendations").json()
    fallback = demo_data.FALLBACK_RECOMMENDATIONS
    for key in (
        "total_recommendations",
        "total_potential_savings_usd",
        "total_potential_carbon_saved_kg",
    ):
        assert fallback[key] == body[key]


def test_fallback_multi_cloud_matches_the_backend_endpoint():
    body = client.get("/api/v1/multi-cloud-summary").json()
    fallback = demo_data.FALLBACK_MULTI_CLOUD
    for provider, values in fallback["providers"].items():
        for key, value in values.items():
            assert body["providers"][provider][key] == value
    assert fallback["aggregate_totals"] == body["aggregate_totals"]


def test_fallback_data_is_labelled_simulated():
    assert demo_data.FALLBACK_MULTI_CLOUD["data_source"] == "simulated"
    assert demo_data.FALLBACK_RECOMMENDATIONS["data_source"] == "simulated"