from datetime import datetime 

import altair as alt
import classifier
import config  # Central settings (backend URL)
import database  # Permanent storage layer
import pandas as pd
import requests
import streamlit as st

# Resolve the backend URL once, before anything else uses it. A bad setting
# stops the page with a clear message instead of a raw error trace.
try:
    BACKEND_URL = config.get_backend_url()
except config.ConfigError as config_error:
    st.error(f"Configuration error: {config_error}")
    st.stop()

# Helper function 1-----------------------------------------------------------------------------------------------
@st.cache_data(ttl=60)
def fetch_multi_cloud_summary():
    """Fetches multi-cloud aggregation metrics from FastAPI backend."""
    try:
        response = requests.get(
            f"{BACKEND_URL}/api/v1/multi-cloud-summary", timeout=5 # the request waits for only 5 seconds for the FastAPI server to give the response
        )
        if response.status_code == 200:  # if the request is successful with status code 200 -> the JSON response given by the server is converted into a python dictionary
            return response.json()
    except Exception: # if soe error occurs throughout this request-response process (such as: the backend might be unavailable or the request might time out.) -> that error is handled using the Exception handler
        st.warning("⚠️ Multi-Cloud API offline. Showing fallback demo data.")

    # Standard Fallback Data -> displayed if the server fails to return the cloud summary
    return {  # if an exeption occurs -> this fallback data (cloud summary) is returned -> so that the dashboard displays something even if the backend is unavailable 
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


# Helper function 2------------------------------------------------------------------------------------------------------------


@st.cache_data(ttl=60)
def fetch_finops_recommendations():
    """Fetches AI FinOps and Carbon optimization recommendations from FastAPI."""
    try: # requesting recommendations from the FastAPI serevr by sending a request for it to the backend url which specifies the address of that fastAPI server
        response = requests.get( 
            f"{BACKEND_URL}/api/v1/recommendations", timeout=5
        )
        if response.status_code == 200:
            return response.json()
    except Exception:
        st.warning("⚠️ Recommendations API offline. Showing fallback demo data.")

    # Standard Fallback Data -> these recommendations are returned if the server fails to return the actual carbon optimization recommendations
    return {
        "total_potential_savings_usd": 1058.00,
        "total_potential_carbon_saved_kg": 176.72,
        "recommendations": [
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
            }
        ],
    }


st.set_page_config(page_title="EcoDusk AI Dashboard", page_icon="🌱", layout="wide")

st.title("🌱 EcoDusk AI - Enterprise Sustainability Portal")
st.markdown(
    "Automating clean computing and reducing enterprise Scope 3 carbon footprints."
)
st.write("---")

col1, col2, col3 = st.columns(3) # creating placeholders for 3 columns 

backend_online = False 
savings_pct = 0.0 # stores the calaulated carbon saving percentages
best_hour = 0 # stores the recommended hour for running a task

try:
    # 1. Requsiing the current grid carbon intensity from the server whose address is specified in the backend url
    grid_response = requests.get(
        f"{BACKEND_URL}/api/v1/grid-status" # here the requested endpoint is /api/v1/grid-status -> so now as soons as FastAPI receives this request -> it runs the function that is associated to this endpoint 
    ).json()  # Relates to the 2nd endpoint
    current_intensity = grid_response["carbon_intensity"]

    # 2. Requesting the AI recommendation 
    ai_response = requests.get(  # Relates to the 3rd endpoint
        f"{BACKEND_URL}/api/v1/ai-recommendation?current_live_intensity={current_intensity}"
    ).json()

    best_hour = ai_response["recommended_hour_24h"]
    predicted_intensity = ai_response["predicted_carbon_intensity"]

    savings_pct = round(
        ((current_intensity - predicted_intensity) / current_intensity) * 100, 1
    )
    backend_online = True

    with col1: # actually filling up the column placeholders 
        st.metric(
            label="Current Grid Carbon Intensity",
            value=f"{current_intensity} gCO2/kWh",
        )
    with col2:
        st.metric(label="AI Recommended Run Time", value=f"{best_hour}:00 Local Time")
    with col3:
        st.metric(
            label="Predicted Carbon Drop",
            value=f"{predicted_intensity} gCO2/kWh",
            delta=f"-{savings_pct}% Carbon",
        )

    # Render the 24-Hour Forecast Chart
    st.write("---")
    st.subheader("📊 AI-Predicted 24-Hour Regional Grid Carbon Timeline")
    forecast_data = pd.DataFrame(ai_response["hourly_forecast"])

    chart = (
        alt.Chart(forecast_data)
        .mark_line(color="#10b981", strokeWidth=3)
        .encode(
            x=alt.X(
                "hour:Q",
                title="Hour of the Day (24h Scale)",
                scale=alt.Scale(domain=[0, 23]),
            ),
            y=alt.Y("predicted_intensity:Q", title="Carbon Intensity (gCO2/kWh)"),
            tooltip=["hour", "predicted_intensity"],
        )
        .properties(height=300)
        .interactive()
    )

    points = (
        alt.Chart(forecast_data)
        .mark_point(color="#34d399", size=60)
        .encode(x="hour:Q", y="predicted_intensity:Q")
    )
    st.altair_chart(chart + points, use_container_width=True)

except Exception as e:
    st.error(
        "Could not connect to the EcoDusk AI core server. Please verify Uvicorn is running and the backend URL setting is correct."
    )

st.write("---")

# Interacting and Scheduling Section
st.subheader("🤖 Automated Task Scheduler Agent")

with st.form("task_scheduler_form"):
    task_name = st.text_input(
        "Enter Cloud Job Name:",
        value="Run regular batch backup of historical user analytics databases",
    )
    selected_provider = st.selectbox(
        "Target Cloud Provider:",
        ["AWS (Amazon Web Services)", "Microsoft Azure", "GCP (Google Cloud Platform)"],
    )
    developer_group = st.selectbox(
        "Engineering Team Cluster:",
        ["Data Science Core", "DevOps Infrastructure", "QA Automation Testing"],
    )

    submit_button = st.form_submit_button("Route Task to EcoOps Agent")

    if submit_button:
        if not backend_online:
            st.error(
                "Cannot route scheduling tasks while the core optimization server is offline."
            )
        else:
            with st.spinner("🤖 AI Agent evaluating workflow safety impact..."):
                ai_decision = classifier.classify_cloud_task(task_name)
                classification = ai_decision["classification"]
                reason = ai_decision["reason"]

                final_savings = (
                    0.0 if classification == "Mission-Critical" else savings_pct
                )
                final_run_hour = ( # If the task is mission-critical, use the current hour.
                    datetime.now().hour
                    if classification == "Mission-Critical"
                    else best_hour # Otherwise, use the recommended hour from the backend
                ) # The reasoning is that mission-critical work should not be delayed just to wait for a cleaner electricity period.

                database.log_task( # saving the user entered task in the task_logs database using the log_task()
                    task_name,
                    developer_group,
                    classification,
                    final_run_hour,
                    final_savings,
                )

            st.write("### 📋 AI Assessment Breakdown:")
            if classification == "Delay-Tolerant":
                st.success(f"✅ **Status: {classification}**")
                st.info(
                    f"🔮 **AI Scheduling Action:** This task has been successfully delayed. It will execute later today at **{best_hour}:00** when the grid is cleanest."
                )
            else:
                st.warning(f"⚠️ **Status: {classification}**")
                st.info(
                    f"🚀 **AI Scheduling Action:** This job affects production/users. Bypassing green delays to guarantee server performance. **Executing instantly.**"
                )

            st.write(f"*AI Contextual Reasoning:* {reason}")

# 🌐 MULTI-CLOUD CARBON FOOTPRINT SECTION
st.write("---")
st.subheader("🌐 Multi-Cloud Carbon & Infrastructure Footprint")

# Fetch data from FastAPI
multi_cloud_data = fetch_multi_cloud_summary()
providers = multi_cloud_data.get("providers", {})

# 1. Top High-Level Metrics Across All Clouds
col1, col2, col3 = st.columns(3)
with col1:
    st.metric(
        label="AWS Total Carbon",
        value=f"{providers.get('AWS', {}).get('total_carbon_tons', 0)} Tons CO₂e",
        delta="12 Active Workloads",
    )
with col2:
    st.metric(
        label="Azure Total Carbon",
        value=f"{providers.get('Azure', {}).get('total_carbon_tons', 0)} Tons CO₂e",
        delta="8 Active Workloads",
    )
with col3:
    st.metric(
        label="GCP Total Carbon",
        value=f"{providers.get('GCP', {}).get('total_carbon_tons', 0)} Tons CO₂e",
        delta="5 Active Workloads",
    )

# 2. Visual Comparative Bar Chart
st.markdown("#### 📊 Comparative Cloud Provider Footprint")

chart_data = pd.DataFrame(
    [
        {
            "Provider": "AWS",
            "Carbon Emission (Tons)": providers.get("AWS", {}).get(
                "total_carbon_tons", 0
            ),
            "Spend ($)": providers.get("AWS", {}).get("infrastructure_spend_usd", 0),
        },
        {
            "Provider": "Azure",
            "Carbon Emission (Tons)": providers.get("Azure", {}).get(
                "total_carbon_tons", 0
            ),
            "Spend ($)": providers.get("Azure", {}).get("infrastructure_spend_usd", 0),
        },
        {
            "Provider": "GCP",
            "Carbon Emission (Tons)": providers.get("GCP", {}).get(
                "total_carbon_tons", 0
            ),
            "Spend ($)": providers.get("GCP", {}).get("infrastructure_spend_usd", 0),
        },
    ]
)

# Render Bar Chart
st.bar_chart(
    chart_data,
    x="Provider",
    y="Carbon Emission (Tons)",
    color="Provider",
    use_container_width=True,
)

# Rendering FinOps and Carbon Recommendations section---------------------------------------------------------------

st.write("---")
st.subheader("💡 AI Resource Optimization & FinOps Engine")

rec_data = fetch_finops_recommendations()
total_savings = rec_data.get("total_potential_savings_usd", 0)
total_carbon_saved = rec_data.get("total_potential_carbon_saved_kg", 0)

# Summary Banner
banner_col1, banner_col2 = st.columns(2)
with banner_col1:
    st.info(f"💵 **Potential Monthly Cost Savings:** ${total_savings:,.2f}")
with banner_col2:
    st.success(
        f"🌱 **Potential Monthly Carbon Reduction:** {total_carbon_saved:,.2f} kg CO₂e"
    )

st.markdown("#### Actionable Optimization Opportunities")

# Render each recommendation as a card
for rec in rec_data.get("recommendations", []):
    with st.expander(
        f"🔹 [{rec['provider']}] {rec['category']}: {rec['resource_name']}",
        expanded=True,
    ):
        col_a, col_b, col_c = st.columns([2, 1, 1])

        with col_a:
            st.write(f"**Issue:** {rec['issue_description']}")
            st.write(f"**Recommendation:** {rec['recommended_action']}")
            st.caption(f"Resource ID: `{rec['resource_id']}`")

        with col_b:
            st.metric(
                label="Est. Monthly Savings",
                value=f"${rec['monthly_savings_usd']:,.2f}",
            )

        with col_c:
            st.metric(
                label="Est. Carbon Reduction",
                value=f"{rec['monthly_carbon_saved_kg']} kg CO₂e",
            )

# 📜 DISPLAY HISTORIC AUDIT LOG TABLE & SUMMARY----------------------------------------------------------------------
st.write("---")
st.subheader("📜 Enterprise Core Green Audit Logs")
st.markdown(
    "A permanent historical ledger of all intercepted pipelines managed by the optimization agent."
)

# Pull live logs from our database file
raw_logs = database.get_all_logs()

if raw_logs:  # if there are any records inside the raw_logs -> the if condition becomes True -> if block is executed.
    # Format database rows into a clean visual data grid table
    log_df = pd.DataFrame(
        raw_logs,
        columns=[
            "Task Name",
            "Engineering Team",
            "AI Classification",
            "Scheduled Hour",
            "Carbon Saved %",
            "Logged Timestamp",
        ],
    )

    st.write("---")
    st.subheader("📊 Executive Carbon & Financial Compliance Summary (30-Day View)")
    st.markdown(
        "Cumulative multi-tenant infrastructure metrics translating grid deferrals into corporate ESG capital values."
    )

    total_delayed_tasks = len(log_df[log_df["AI Classification"] == "Delay-Tolerant"])

    total_co2_offset = round(total_delayed_tasks * 0.45, 2)
    total_usd_saved = round(total_delayed_tasks * 12.50, 2)

    # Render Executive Financial & ESG KPI Cards
    exec_col1, exec_col2, exec_col3 = st.columns(3)
    with exec_col1:
        st.metric(
            label="Total Carbon Offset (Tons)",
            value=f"{total_co2_offset} MT CO2e",
            help="Metric Tons of Carbon Dioxide equivalent diverted from regional power plants via AI-driven diurnal load shifting.",
        )
    with exec_col2:
        st.metric(
            label="Infrastructure Spend Saved",
            value=f"${total_usd_saved} USD",
            help="Total compute spend saved by deferring workloads to non-peak pricing hours and clean windows.",
        )
    with exec_col3:
        st.metric(
            label="Total Intercepted Pipelines",
            value=f"{len(log_df)} Total Runs",
            help="Total automated software compilation and data engineering tasks parsed by the EcoOps AI Core Gate.",
        )

    st.markdown("### 📋 Downloadable Compliance Documentation")

    # Convert dataframe into standard download-ready CSV payload bytes
    csv_data = log_df.to_csv(index=False).encode("utf-8")

    st.download_button(
        label="📥 Export Official Corporate Compliance Report (CSV)",
        data=csv_data,
        file_name=f"ecoops_sustainability_compliance_report_{datetime.now().strftime('%Y-%m-%d')}.csv",
        mime="text/csv",
        use_container_width=True,
    )

    st.write("### 🗂️ Detailed Pipeline Audit Trail")
    st.dataframe(log_df, use_container_width=True)

else:
    st.info(
        "No tasks logged yet. Submit your first cloud job above to generate an audit entry!"
    )
