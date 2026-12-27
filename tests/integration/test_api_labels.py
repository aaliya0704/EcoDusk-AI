"""Tests for the labelling of simulated data in main.py."""

from fastapi.testclient import TestClient

import main

client = TestClient(main.app)


def test_multi_cloud_summary_is_labelled_simulated():
    response = client.get("/api/v1/multi-cloud-summary") # sends a GET request to the specified url
    assert response.status_code == 200  # checks if the request succeeded
    assert response.json()["data_source"] == "simulated" # converts the json response body into python dictionary -> retireves the value of the data_source key and checks it its value is "simulated" -> if yes the test passes
    # if later the "simulated" label is removed. the test fails

def test_recommendations_are_labelled_simulated(): 
    response = client.get("/api/v1/recommendations")
    assert response.status_code == 200
    assert response.json()["data_source"] == "simulated"


def test_recommendations_docstring_does_not_claim_ai():
    doc = main.get_optimization_recommendations.__doc__
    assert "AI-generated" not in doc
    assert "simulated" in doc.lower()

def test_recommendation_totals_are_rounded_and_consistent():
    body = client.get("/api/v1/recommendations").json()
    recs = body["recommendations"]
    assert body["total_recommendations"] == len(recs)
    assert body["total_potential_savings_usd"] == round(body["total_potential_savings_usd"], 2)
    assert body["total_potential_carbon_saved_kg"] == round(body["total_potential_carbon_saved_kg"], 2)
    assert abs(body["total_potential_savings_usd"] - sum(r["monthly_savings_usd"] for r in recs)) < 0.01
    assert abs(body["total_potential_carbon_saved_kg"] - sum(r["monthly_carbon_saved_kg"] for r in recs)) < 0.01