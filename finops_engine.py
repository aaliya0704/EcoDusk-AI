"""
finops_engine.py - AI Resource Optimization & Carbon Analysis Engine
Evaluates cloud infrastructure utilization telemetry to generate
cost-saving and carbon-reduction recommendations.
"""

from typing import List, Dict, Any


class FinOpsEngine:
    def __init__(self): # this __init__ runs when the an instance of the FinOpsEngine calss is created
        # Default emission factor: ~0.385 kg CO2e per kWh (US average grid mix)
        self.grid_emission_factor_kg_kwh = 0.385  # This is an assumed US-average grid emission factor

    def analyze_resources(self) -> List[Dict[str, Any]]:
        """
        Scans infrastructure telemetry for inefficiencies and generates actionable recommendations.
        """
        # Simulated resource telemetry
        simulated_resources = [
            { # Resourse 1 -> Underutilized virtual Machine resource of AWS
                "id": "i-0a8f9c123b456789a",
                "name": "VM-prod-analytics-14",
                "provider": "AWS",
                "region": "us-east-1",
                "resource_type": "EC2 (t3.2xlarge)",
                "avg_cpu_utilization_30d": 5.8,  # Underutilized (<10%)
                "monthly_cost_usd": 320.0,
                "est_kwh_monthly": 180.0,
                "issue": "UNDERUTILIZED_VM",
            },
            {  # Resource 2 -> Idle GPU of Azure
                "id": "gpu-cl-p3-07",
                "name": "GPU-Cluster-Node-07",
                "provider": "Azure",
                "region": "westeurope",
                "resource_type": "NC6s_v3 (NVIDIA V100)",
                "idle_hours_consecutive": 14,  # Idle GPU (>6 hrs)
                "monthly_cost_usd": 850.0,
                "est_kwh_monthly": 420.0,
                "issue": "IDLE_GPU",
            },
            { # Resource 3 -> Unattached storage of GCP
                "id": "vol-0e312bc9876543210",
                "name": "unused-backup-vol-2024",
                "provider": "GCP",
                "region": "us-central1",
                "resource_type": "Persistent Disk (1TB SSD)",
                "attached": False,  # Orphaned storage
                "monthly_cost_usd": 170.0,
                "est_kwh_monthly": 15.0,
                "issue": "ORPHANED_STORAGE",
            },
        ]

        recommendations = []

        for item in simulated_resources:
            issue = item["issue"]

            if issue == "UNDERUTILIZED_VM":
                potential_savings_usd = round(  # Calculating potential savings
                    item["monthly_cost_usd"] * 0.65, 2
                )  # Downsize savings ~65%
                carbon_saved_kg = round(
                    item["est_kwh_monthly"] * 0.60 * self.grid_emission_factor_kg_kwh, 2
                )

                recommendations.append(
                    {
                        "resource_id": item["id"],
                        "resource_name": item["name"],
                        "provider": item["provider"],
                        "category": "Right-Sizing",
                        "issue_description": f"Averaged only {item['avg_cpu_utilization_30d']}% CPU utilization over the last 30 days.",
                        "recommended_action": f"Downsize instance from {item['resource_type']} to a smaller instance family.",
                        "monthly_savings_usd": potential_savings_usd,
                        "monthly_carbon_saved_kg": carbon_saved_kg,
                        "action_code": "DOWNSIZE_VM",
                    }
                )

            elif issue == "IDLE_GPU":
                potential_savings_usd = round(item["monthly_cost_usd"] * 0.80, 2)
                carbon_saved_kg = round(
                    item["est_kwh_monthly"] * 0.80 * self.grid_emission_factor_kg_kwh, 2
                )

                recommendations.append(
                    {
                        "resource_id": item["id"],
                        "resource_name": item["name"],
                        "provider": item["provider"],
                        "category": "Idle Compute",
                        "issue_description": f"GPU instance has been completely idle for {item['idle_hours_consecutive']} consecutive hours.",
                        "recommended_action": "Stop or auto-hibernate GPU cluster node when not processing active workloads.",
                        "monthly_savings_usd": potential_savings_usd,
                        "monthly_carbon_saved_kg": carbon_saved_kg,
                        "action_code": "STOP_GPU",
                    }
                )

            elif issue == "ORPHANED_STORAGE":
                potential_savings_usd = item["monthly_cost_usd"]
                carbon_saved_kg = round(
                    item["est_kwh_monthly"] * self.grid_emission_factor_kg_kwh, 2
                )

                recommendations.append(
                    {
                        "resource_id": item["id"],
                        "resource_name": item["name"],
                        "provider": item["provider"],
                        "category": "Unattached Storage",
                        "issue_description": "Storage volume has been unattached/orphaned for over 15 days.",
                        "recommended_action": "Create a final snapshot and delete unattached storage volume.",
                        "monthly_savings_usd": potential_savings_usd,
                        "monthly_carbon_saved_kg": carbon_saved_kg,
                        "action_code": "DELETE_VOLUME",
                    }
                )

        return recommendations
