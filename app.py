"""
Drought-Smart Crop Planner
──────────────────────────
AI-powered crop risk assessment for drought-aware farming decisions.

Run with:  streamlit run app.py
"""

import streamlit as st
import pandas as pd

from crop_logic import analyze_farm, load_datasets, dataset_summary
from weather import get_weather
from ai import generate_explanation

# ── Page config ─────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Drought-Smart Crop Planner",
    page_icon="🌾",
    layout="wide",
)

# ── Constants ────────────────────────────────────────────────────────────────
FARM_FILE = "data/Synthetic Data - Drought-Smart Crop Planner.xlsx"
CROP_FILE = "data/crop_reference.csv"
PUNE_LAT = 18.5204
PUNE_LON = 73.8567

# ── Load datasets (cached so they are not re-read on every interaction) ──────
@st.cache_data(show_spinner=False)
def load_data():
    try:
        return load_datasets(FARM_FILE, CROP_FILE)
    except FileNotFoundError as e:
        return None, str(e)


@st.cache_data(show_spinner=False)
def fetch_weather():
    return get_weather(PUNE_LAT, PUNE_LON)


# ── Header ───────────────────────────────────────────────────────────────────
st.title("🌾 Drought-Smart Crop Planner")
st.markdown(
    "**AI-powered crop risk assessment for drought-aware farming decisions**"
)
st.divider()

# ── Load data ────────────────────────────────────────────────────────────────
farm_data, crop_data = load_data()

if farm_data is None:
    st.error(
        f"❌ Could not load dataset files.\n\n{crop_data}\n\n"
        "Make sure both files exist inside the `data/` folder and re-run the app."
    )
    st.stop()

farm_ids = sorted(farm_data["Farm_ID"].tolist())

# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.header("🌱 Farm Selection")

    selected_farm_id = st.selectbox("Select Farm ID", farm_ids)

    # Show quick farm info
    farm_row = farm_data[farm_data["Farm_ID"] == selected_farm_id].iloc[0]

    st.markdown("---")
    st.markdown("**Selected Farm Details**")
    st.markdown(f"- **Farm ID:** {selected_farm_id}")
    st.markdown(f"- **Crop:** {farm_row['Crop_Selected']}")
    st.markdown(f"- **3-Month Precipitation:** {farm_row['3Mo_Precip_Forecast_mm']} mm")
    st.markdown(f"- **Soil Moisture:** {farm_row['Current_Soil_Moisture_pct']}%")

    st.markdown("---")
    analyze_clicked = st.button("🔍 Analyze Farm", use_container_width=True)

    st.markdown("---")
    st.caption("📍 Live weather data uses Pune, India coordinates (demo location).")

# ── Live Weather Section ──────────────────────────────────────────────────────
st.subheader("🌦️ Live Weather — Open-Meteo (Pune, India)")
st.caption(
    "These are live values fetched from Open-Meteo for the demo location. "
    "They are **not** the 3-month synthetic forecast used for farm assessment."
)

with st.spinner("Fetching live weather data…"):
    weather = fetch_weather()

if weather:
    col1, col2 = st.columns(2)

    total_7day_rain = sum(r for r in weather["precipitation"] if r is not None)
    with col1:
        st.metric("7-Day Total Precipitation", f"{total_7day_rain:.1f} mm")
    with col2:
        sm = weather["soil_moisture_pct"]
        sm_display = f"{sm:.1f}%" if sm is not None else "N/A"
        st.metric("Current Soil Moisture", sm_display)

    # Precipitation chart
    precip_values = [p if p is not None else 0.0 for p in weather["precipitation"]]
    weather_df = pd.DataFrame(
        {"Date": weather["dates"], "Precipitation (mm)": precip_values}
    ).set_index("Date")

    st.markdown("**7-Day Precipitation Forecast**")
    st.bar_chart(weather_df)
else:
    st.warning(
        "⚠️ Could not fetch live weather data from Open-Meteo. "
        "Check your internet connection and try again."
    )

st.divider()

# ── Farm Analysis ─────────────────────────────────────────────────────────────
if analyze_clicked:
    with st.spinner(f"Running Yield Optimizer for {selected_farm_id}…"):
        result = analyze_farm(selected_farm_id, farm_data, crop_data)

    if result is None:
        st.error(f"Farm ID **{selected_farm_id}** was not found in the dataset.")
    else:
        # ── Yield Optimizer result card ──────────────────────────────────────
        st.subheader("📊 Yield Optimizer Assessment")

        risk = result["alert"]
        if "High Risk" in risk:
            card_color = "#fff3cd"   # amber
            border_color = "#e0a800"
        else:
            card_color = "#d4edda"   # green
            border_color = "#28a745"

        st.markdown(
            f"""
            <div style="
                background-color: {card_color};
                border-left: 6px solid {border_color};
                padding: 1.2rem 1.5rem;
                border-radius: 6px;
                margin-bottom: 1rem;
            ">
                <h4 style="margin:0 0 0.6rem 0;">Farm {result['farm_id']} — {result['crop']}</h4>
                <p style="margin:0.2rem 0"><strong>3-Month Precipitation Forecast:</strong> {result['precipitation_3mo']} mm</p>
                <p style="margin:0.2rem 0"><strong>Current Soil Moisture:</strong> {result['soil_moisture']}%</p>
                <p style="margin:0.2rem 0"><strong>Water Requirement:</strong> {result['water_requirement']}</p>
                <p style="margin:0.2rem 0"><strong>Drought Resistance:</strong> {result['drought_resistance']}</p>
                <hr style="margin:0.8rem 0; border-color:{border_color}">
                <p style="margin:0.2rem 0; font-size:1.1rem"><strong>Risk: {result['alert']}</strong></p>
                <p style="margin:0.2rem 0"><strong>Recommendation:</strong> {result['recommendation']}</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        # ── AI explanation ───────────────────────────────────────────────────
        st.subheader("🤖 AI Agricultural Advisor")

        with st.spinner("Generating AI explanation…"):
            explanation = generate_explanation(result)

        if explanation:
            st.info(explanation)
        else:
            st.warning(
                "AI explanation is currently unavailable, but the crop assessment "
                "above is still accurate and based on the deterministic Yield Optimizer."
            )

# ── Dataset Overview ──────────────────────────────────────────────────────────
st.divider()
st.subheader("📋 Dataset Overview")

summary = dataset_summary(farm_data)

col1, col2, col3, col4 = st.columns(4)
col1.metric("Total Farms", summary["total_farms"])
col2.metric("🚨 High Risk", summary["high_risk"])
col3.metric("✅ Safe to Plant", summary["safe"])
col4.metric("Most Common Crop", summary["most_common_crop"])

# Risk breakdown chart
risk_df = pd.DataFrame(
    {
        "Status": ["🚨 High Risk", "✅ Safe to Plant"],
        "Count": [summary["high_risk"], summary["safe"]],
    }
).set_index("Status")

st.markdown("**Risk Distribution across All Farms**")
st.bar_chart(risk_df)

# Full dataset table (collapsed by default)
with st.expander("View full farm dataset"):
    st.dataframe(farm_data, use_container_width=True)

# ── Footer ────────────────────────────────────────────────────────────────────
st.divider()
st.caption(
    "🌾 Drought-Smart Crop Planner · "
    "Deterministic risk assessment by Yield Optimizer · "
    "Natural-language explanation by Hugging Face GenAI · "
    "Live weather by Open-Meteo"
)
