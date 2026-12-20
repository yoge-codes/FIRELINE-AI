
import streamlit as st
import numpy as np
import pandas as pd

from frontend.controls import render_controls
from frontend.map_view import render_forest_map
from frontend.analytics import render_analytics
from frontend.simulation_panel import render_simulation_panel
from backend.simulation_manager import get_forest_data
from config import GRID_SIZE, TOTAL_CELLS


# ==========================================================
# FIRELINE 2.0 - NEXORA COMMAND CENTER
# ==========================================================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Orbitron:wght@500;600;700;800&family=Inter:wght@400;500;600;700&display=swap');

.stApp {
    background:
        radial-gradient(circle at 10% 0%, #173d24 0%, transparent 30%),
        linear-gradient(135deg, #06100a, #0b1b11 55%, #06100b);
    color: #e9f5ed;
    font-family: 'Inter', sans-serif;
}

header[data-testid="stHeader"] {
    background: transparent;
}

section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0c2114, #07120b);
    border-right: 1px solid #28583a;
}

/* SIDEBAR TEXT VISIBILITY */
section[data-testid="stSidebar"] [data-testid="stWidgetLabel"],
section[data-testid="stSidebar"] [data-testid="stWidgetLabel"] p,
section[data-testid="stSidebar"] label,
section[data-testid="stSidebar"] .stMarkdown,
section[data-testid="stSidebar"] .stMarkdown p,
section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {
    color: #FFFFFF !important;
}

.block-container {
    max-width: 1600px;
    padding-top: 1.5rem;
    padding-bottom: 2rem;
}

h1, h2, h3 {
    color: #e9f5ed !important;
}

.hero {
    padding: 35px;
    border: 1px solid #32784a;
    border-radius: 20px;
    background: linear-gradient(115deg, #143b23, #0b1d12 65%, #1b321c);
    box-shadow: 0 10px 35px rgba(0,0,0,.25);
    margin-bottom: 25px;
}

.hero-title {
    font-family: 'Orbitron', sans-serif;
    font-size: clamp(32px, 5vw, 54px);
    font-weight: 800;
    letter-spacing: 4px;
    color: #55ed8a;
}

.hero-subtitle {
    color: #b7d6c0;
    letter-spacing: 2px;
    font-size: 12px;
    margin-top: 10px;
}

.hero-status {
    display: inline-block;
    color: #65f397;
    border: 1px solid #25894a;
    background: #10351e;
    padding: 9px 16px;
    border-radius: 30px;
    font-size: 11px;
    font-weight: 700;
    margin-top: 20px;
}

.section-label {
    color: #67e994;
    font-family: 'Orbitron', sans-serif;
    font-size: 13px;
    letter-spacing: 1.5px;
    border-bottom: 1px solid #28583a;
    padding-bottom: 10px;
    margin: 30px 0 18px 0;
}

div[data-testid="stMetric"] {
    background: linear-gradient(145deg, #142d1d, #0a1910);
    border: 1px solid #28583a;
    border-radius: 14px;
    padding: 17px;
}

div[data-testid="stMetricLabel"] {
    color: #9bb9a4;
}

div[data-testid="stMetricValue"] {
    color: #55ed8a;
}

div[data-testid="stButton"] button {
    background: linear-gradient(90deg, #16783b, #24b85c);
    color: white;
    border: 1px solid #54e989;
    border-radius: 9px;
    font-weight: 700;
}

div[data-testid="stButton"] button:hover {
    background: linear-gradient(90deg, #219c4e, #35d875);
    color: white;
}

.footer {
    text-align: center;
    color: #789783;
    font-size: 11px;
    letter-spacing: 1px;
    padding: 30px 0 10px 0;
}
</style>
""", unsafe_allow_html=True)


# ==========================================================
# SIDEBAR CONTROLS
# ==========================================================

settings = render_controls()

temperature = settings["temperature"]
humidity = settings["humidity"]
wind_speed = settings["wind_speed"]
wind_direction = settings["wind_direction"]
status = settings["status"]


# ==========================================================
# HEADER
# ==========================================================

st.markdown("""
<div class="hero">
    <div class="hero-title">FIRELINE 2.0</div>
    <div class="hero-subtitle">
        WILDFIRE SIMULATION & RESPONSE INTELLIGENCE
    </div>
    <div class="hero-status">
        ● COMMAND CENTER ACTIVE
    </div>
    <p style="color:#9fbea8; margin-top:20px;">
        NEXORA | KNOWLEDGE INSTITUTE OF TECHNOLOGY
    </p>
    <p style="color:#9fbea8; font-size:12px;">
        SYNTHETIC SIMULATION ENVIRONMENT
    </p>
</div>
""", unsafe_allow_html=True)


# ==========================================================
# SYSTEM OVERVIEW
# ==========================================================

st.markdown(
    '<div class="section-label">SYSTEM OVERVIEW</div>',
    unsafe_allow_html=True
)

c1, c2, c3 = st.columns(3)

with c1:
    st.metric("APPLICATION", "ACTIVE")

with c2:
    st.metric("FOREST GRID", f"{GRID_SIZE} × {GRID_SIZE}")

with c3:
    st.metric("TOTAL GRID CELLS", f"{TOTAL_CELLS:,}")


# ==========================================================
# ENVIRONMENTAL CONDITIONS
# ==========================================================

st.markdown(
    '<div class="section-label">ENVIRONMENTAL CONDITIONS</div>',
    unsafe_allow_html=True
)

e1, e2, e3, e4 = st.columns(4)

with e1:
    st.metric("TEMPERATURE", f"{temperature} °C")

with e2:
    st.metric("HUMIDITY", f"{humidity}%")

with e3:
    st.metric("WIND SPEED", f"{wind_speed} km/h")

with e4:
    st.metric("WIND DIRECTION", str(wind_direction))


# ==========================================================
# FOREST INTELLIGENCE MAP
# ==========================================================

st.markdown(
    '<div class="section-label">FOREST INTELLIGENCE MAP</div>',
    unsafe_allow_html=True
)

st.caption(
    "Static generated forest dataset. "
    "This map is separate from the PS1 mission simulation."
)

render_forest_map()


# ==========================================================
# RISK DATA EXTRACTION
# ==========================================================

def extract_risk_grid(data):

    if isinstance(data, pd.DataFrame):

        if "fire_risk" in data.columns:
            values = data["fire_risk"].to_numpy()

        elif "risk" in data.columns:
            values = data["risk"].to_numpy()

        else:
            raise ValueError("Risk column not found.")

    elif isinstance(data, dict):

        if "fire_risk" in data:
            values = data["fire_risk"]

        elif "risk" in data:
            values = data["risk"]

        elif "forest_data" in data:
            return extract_risk_grid(data["forest_data"])

        else:
            raise ValueError("Risk data not found.")

    else:
        values = data

    risk_array = np.asarray(values, dtype=float)

    if risk_array.size == TOTAL_CELLS:
        risk_array = risk_array.reshape(GRID_SIZE, GRID_SIZE)

    if risk_array.shape != (GRID_SIZE, GRID_SIZE):
        raise ValueError(
            f"Unexpected risk data shape: {risk_array.shape}"
        )

    if not np.isfinite(risk_array).all():
        raise ValueError("Risk data contains invalid values.")

    return np.clip(risk_array, 0, 100)


forest_data = get_forest_data()

try:
    risk = extract_risk_grid(forest_data)

except (ValueError, TypeError, KeyError) as error:
    st.error(f"Forest risk data error: {error}")
    st.stop()


# ==========================================================
# THREAT INTELLIGENCE
# ==========================================================

st.markdown(
    '<div class="section-label">FOREST THREAT INTELLIGENCE</div>',
    unsafe_allow_html=True
)

low = int((risk < 40).sum())
moderate = int(((risk >= 40) & (risk < 60)).sum())
high = int(((risk >= 60) & (risk < 80)).sum())
critical = int((risk >= 80).sum())

m1, m2, m3, m4 = st.columns(4)

with m1:
    st.metric("LOW RISK", f"{low:,}")

with m2:
    st.metric("MODERATE RISK", f"{moderate:,}")

with m3:
    st.metric("HIGH RISK", f"{high:,}")

with m4:
    st.metric("CRITICAL RISK", f"{critical:,}")

total_high = high + critical
average_risk = float(risk.mean())

s1, s2 = st.columns(2)

with s1:
    st.metric(
        "HIGH / CRITICAL CELLS",
        f"{total_high:,}",
        f"{(total_high / TOTAL_CELLS) * 100:.1f}% of grid"
    )

with s2:
    st.metric(
        "AVERAGE FOREST RISK SCORE",
        f"{average_risk:.1f}/100"
    )


# ==========================================================
# ANALYTICS
# ==========================================================

st.markdown(
    '<div class="section-label">ANALYTICS & INSIGHTS</div>',
    unsafe_allow_html=True
)

render_analytics(
    risk,
    temperature,
    humidity,
    wind_speed
)


# ==========================================================
# RESPONSE INTELLIGENCE
# ==========================================================

st.markdown(
    '<div class="section-label">RESPONSE INTELLIGENCE</div>',
    unsafe_allow_html=True
)

r1, r2 = st.columns(2)

with r1:
    st.metric("PROTOTYPE RESPONSE UNITS", "3")

with r2:
    st.metric("SIMULATION CONTROL", str(status).upper())


# ==========================================================
# PS1 MISSION SIMULATION
# ==========================================================

st.markdown(
    '<div class="section-label">PS1 MISSION SIMULATION</div>',
    unsafe_allow_html=True
)

st.caption(
    "PS1 uses a separate synthetic simulation engine. "
    "Its changing grid is displayed in the mission panel."
)

render_simulation_panel(settings)


# ==========================================================
# DISCLAIMER
# ==========================================================

st.info(
    "FIRELINE 2.0 is an educational prototype using synthetic "
    "forest and environmental data. It is not a real-world "
    "wildfire detection, forecasting, or emergency-response system."
)


# ==========================================================
# FOOTER
# ==========================================================

st.markdown("""
<div class="footer">
    FIRELINE 2.0 | NEXORA | OOTY HACKS 2026
    <br><br>
    SYNTHETIC SIMULATION ENVIRONMENT
    <br>
    NOT FOR REAL-WORLD FIRE RESPONSE
</div>
""", unsafe_allow_html=True)
