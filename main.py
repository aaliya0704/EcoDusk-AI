import os  # <-- NEW: For reading environment configurations
from datetime import datetime, timezone
import math
from typing import Dict, List

import brain
from dotenv import load_dotenv  # <-- NEW: For loading the .env file
from fastapi import FastAPI, HTTPException
import numpy as np
from pydantic import BaseModel
import requests
from finops_engine import FinOpsEngine

# Load environment mappings at application startup
load_dotenv()

app = FastAPI(
    title="EcoDusk AI - Unified Core Engine"
)  # This creates a FastAPI application

# Read the URL securely from the environment with a backup fallback
GRID_API_URL = os.getenv(
    "PUBLIC_GRID_API_URL", "https://api.carbonintensity.org.uk/intensity"
)


class GridMetric(BaseModel):
    region: str
    carbon_intensity: int
    timestamp: str
    source: str


class AIRecommendation(BaseModel):
    recommended_hour_24h: int
    predicted_carbon_intensity: float
    hourly_forecast: List[Dict[str, float]]
    status: str


@app.get("/")
def root():
    return {"status": "EcoDusk AI Integrated Core Operational"}


@app.get("/api/v1/grid-status", response_model=GridMetric)
def get_live_grid_data(region: str = "UK-MAIN"):
    try:
        # Securely using the environment variable instead of a hardcoded string
        response = requests.get(GRID_API_URL, timeout=4)

        if response.status_code == 200:
            data = response.json()
            live_intensity = data["data"][0]["intensity"]["actual"]

            if live_intensity is None:
                live_intensity = data["data"][0]["intensity"]["forecast"]

            return {
                "region": region,
                "carbon_intensity": int(live_intensity),
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "source": "National Grid ESO Live API Gateway",
            }

    except Exception as api_error:
        print(
            f"[⚠️ Ingestion Warning] Live feed offline ({str(api_error)}). Activating smart simulation fallback..."
        )

    # ─── GRACEFUL FALLBACK SYSTEM ───
    current_hour = datetime.now().hour
    if 11 <= current_hour <= 15:
        fallback_intensity = 150
    elif 18 <= current_hour <= 22:
        fallback_intensity = 480
    else:
        fallback_intensity = 310

    return {
        "region": region,
        "carbon_intensity": fallback_intensity,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "source": "EcoOps Internal Simulation Core (API Offline Fallback)",
    }


@app.get("/api/v1/ai-recommendation", response_model=AIRecommendation)
def get_ai_scheduling_prediction(current_live_intensity: float = 310.0):
    try:
        all_hours = np.array([[h] for h in range(24)])
        predicted_scores = brain.ai_brain.predict(all_hours)

        best_hour = int(np.argmin(predicted_scores))

        model_baseline = (
            predicted_scores[datetime.now().hour]
            if datetime.now().hour < 24
            else predicted_scores[0]
        )
        scaling_ratio = current_live_intensity / model_baseline

        forecast_list = []
        for h, score in enumerate(predicted_scores):
            scaled_score = round(score * scaling_ratio, 1)
            forecast_list.append({"hour": h, "predicted_intensity": scaled_score})

        lowest_score = forecast_list[best_hour]["predicted_intensity"]

        return {
            "recommended_hour_24h": best_hour,
            "predicted_carbon_intensity": lowest_score,
            "hourly_forecast": forecast_list,
            "status": "AI Optimization Recommendation and Dynamic Forecast Synchronized Successfully",
        }
    except Exception as e:
        raise HTTPException(
            status_code=500, detail=f"AI Engine Inference Failure: {str(e)}"
        )


# --- Multi-Cloud Provider Mappings & Aggregation ---

CLOUD_PROVIDERS = {
    "AWS": {
        "regions": [
            "us-east-1 (N. Virginia)",
            "eu-west-1 (Ireland)",
            "ap-south-1 (Mumbai)",
        ],
        "base_intensity_factor": 1.15,  # Relative multiplier for simulation
        "color": "#FF9900",
    },
    "Azure": {
        "regions": [
            "eastus (Virginia)",
            "westeurope (Netherlands)",
            "centralindia (Pune)",
        ],
        "base_intensity_factor": 0.92,
        "color": "#0089D6",
    },
    "GCP": {
        "regions": [
            "us-central1 (Iowa)",
            "europe-west1 (Belgium)",
            "asia-south1 (Mumbai)",
        ],
        "base_intensity_factor": 0.78,
        "color": "#4285F4",
    },
}


@app.get("/api/v1/multi-cloud-summary")
async def get_multi_cloud_summary():
    """
    Returns aggregated carbon emission and workload metrics broken down by Cloud Provider.

    NOTE: these figures are hard-coded demo data, not real cloud telemetry.
    """
    # Simulated breakdown matching your target architecture metrics
    return {
        "status": "success",
        "data_source": "simulated",
        "providers": {
            "AWS": {
                "total_carbon_tons": 145.0,
                "infrastructure_spend_usd": 4200.0,
                "active_workloads": 12,
                "primary_region": "us-east-1",
            },
            "Azure": {
                "total_carbon_tons": 83.0,
                "infrastructure_spend_usd": 2850.0,
                "active_workloads": 8,
                "primary_region": "westeurope",
            },
            "GCP": {
                "total_carbon_tons": 52.0,
                "infrastructure_spend_usd": 1600.0,
                "active_workloads": 5,
                "primary_region": "us-central1",
            },
        },
        "aggregate_totals": {
            "total_carbon_tons": 280.0,
            "total_spend_usd": 8650.0,
            "total_workloads": 25,
        },
    }


finops_analyzer = FinOpsEngine()   # here we create the constructor of the FinOpsEngine class -> as soon as we create the instance the __init__() is called from the finOpsEngine .py module -> from this point the programs heads into finopsengine.py module and executes it and then comes back here


@app.get("/api/v1/recommendations")
async def get_optimization_recommendations():
    """
    Returns rule-based FinOps cost and carbon optimization recommendations.

    NOTE: the resource data behind these recommendations is simulated, and the
    savings are estimates from fixed rules, not from real cloud telemetry.
    """
    recs = finops_analyzer.analyze_resources()  # here main.py is calling the finops_analyzer.analyze_resources() from finops_engine.py

    total_savings_usd = round(sum(r["monthly_savings_usd"] for r in recs), 2)
    total_carbon_saved_kg = round(sum(r["monthly_carbon_saved_kg"] for r in recs), 2)

    return {
        "status": "success",
        "data_source": "simulated",
        "total_recommendations": len(recs),
        "total_potential_savings_usd": total_savings_usd,
        "total_potential_carbon_saved_kg": total_carbon_saved_kg,
        "recommendations": recs,
    }
