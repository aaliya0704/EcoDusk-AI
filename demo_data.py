"""Simulated demo data shown by the dashboard when the backend is unavailable.

These values mirror what the backend's simulated endpoints return. Every
response carries data_source = "simulated", so the dashboard can label it.
"""

FALLBACK_MULTI_CLOUD = {
    "data_source": "simulated",
    "providers": {
        "AWS": {
            "total_carbon_tons": 145.0,
            "infrastructure_spend_usd": 4200.0,
            "active_workloads": 12,
        },
        "Azure": {
            "total_carbon_tons": 83.0,
            "infrastructure_spend_usd": 2850.0,
            "active_workloads": 8,
        },
        "GCP": {
            "total_carbon_tons": 52.0,
            "infrastructure_spend_usd": 1600.0,
            "active_workloads": 5,
        },
    },
    "aggregate_totals": {
        "total_carbon_tons": 280.0,
        "total_spend_usd": 8650.0,
        "total_workloads": 25,
    },
}

_FALLBACK_RECOMMENDATION_ITEMS = [
    {
        "resource_id": "i-0a8f9c123b456789a",
        "resource_name": "VM-prod-analytics-14",
        "provider": "AWS",
        "category": "Right-Sizing",
        "issue_description": "Averaged only 5.8% CPU utilization over the last 30 days.",
        "recommended_action": "Downsize instance from EC2 (t3.2xlarge) to a smaller instance family.",
        "monthly_savings_usd": 208.0,
        "monthly_carbon_saved_kg": 41.58,
        "action_code": "DOWNSIZE_VM",
    },
    {
        "resource_id": "gpu-cl-p3-07",
        "resource_name": "GPU-Cluster-Node-07",
        "provider": "Azure",
        "category": "Idle Compute",
        "issue_description": "GPU instance has been completely idle for 14 consecutive hours.",
        "recommended_action": "Stop or auto-hibernate GPU cluster node when not processing active workloads.",
        "monthly_savings_usd": 680.0,
        "monthly_carbon_saved_kg": 129.36,
        "action_code": "STOP_GPU",
    },
    {
        "resource_id": "vol-0e312bc9876543210",
        "resource_name": "unused-backup-vol-2024",
        "provider": "GCP",
        "category": "Unattached Storage",
        "issue_description": "Storage volume has been unattached/orphaned for over 15 days.",
        "recommended_action": "Create a final snapshot and delete unattached storage volume.",
        "monthly_savings_usd": 170.0,
        "monthly_carbon_saved_kg": 5.78,
        "action_code": "DELETE_VOLUME",
    },
]

FALLBACK_RECOMMENDATIONS = {
    "data_source": "simulated",
    "total_recommendations": len(_FALLBACK_RECOMMENDATION_ITEMS),
    "total_potential_savings_usd": round(
        sum(r["monthly_savings_usd"] for r in _FALLBACK_RECOMMENDATION_ITEMS), 2
    ),
    "total_potential_carbon_saved_kg": round(
        sum(r["monthly_carbon_saved_kg"] for r in _FALLBACK_RECOMMENDATION_ITEMS), 2
    ),
    "recommendations": _FALLBACK_RECOMMENDATION_ITEMS,
}