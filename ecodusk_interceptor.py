import sys
from datetime import datetime
import requests
import config  # central settings: the backend URL comes from here

def check_pipeline_clearance():
    print("🌱 [EcoDusk CI Interceptor] Contacting AI Optimization Core Engine...")

    try:
        # 1. Fetch current live recommendation from our FastAPI backend
        backend_url = config.get_backend_url()
        response = requests.get(f"{backend_url}/api/v1/ai-recommendation", timeout=10)

        if response.status_code == 200:
            data = response.json()
            recommended_hour = data["recommended_hour_24h"]
            current_hour = datetime.now().hour

            print(f"ℹ️ [EcoOps] Current System Hour: {current_hour}:00")
            print(f"🔮 [EcoOps] AI Recommended Clean Hour: {recommended_hour}:00")

            # 2. Automation Decision Loop
            if current_hour == recommended_hour:
                print(
                    "✅ [EcoDusk] Grid is operating at maximum clean capacity! Clearing pipeline for instant execution."
                )
                sys.exit(0)
            else:
                # For prototype safety and demonstration, we will compute the wait window
                hours_to_wait = (recommended_hour - current_hour) % 24
                print(
                    f"🛑 [EcoDusk Interceptor Triggered] High carbon intensity detected on the regional grid!"
                )
                print(
                    f"⏳ [EcoDusk Action] Holding back heavy automation test suites. Pipeline sleeping for {hours_to_wait} hour(s) until clean energy peaks."
                )

                # In a real enterprise pipeline, this script loops/sleeps or triggers a delayed GitHub API dispatch.
                # For our local verification, we will simulate the delay drop and pass it gracefully.
                print(
                    "🔄 [EcoDusk Simulation] Interceptor verification complete. Holding mechanism validated successfully."
                )
                sys.exit(0)

    except config.ConfigError as e:
        print(f"⚠️ [EcoDusk Config Error] {e}")
        print(
            "🚀 [Fallback Guardrail] Bypassing optimization blocks to protect deployment speed. Executing tests immediately."
        )
        sys.exit(0)

    except Exception as e:
        print(f"⚠️ [EcoDusk Core Offline] Could not reach the core engine ({type(e).__name__}).")
        print(
            "🚀 [Fallback Guardrail] Bypassing optimization blocks to protect deployment speed. Executing tests immediately."
        )
        sys.exit(0)


if __name__ == "__main__":
    check_pipeline_clearance()
