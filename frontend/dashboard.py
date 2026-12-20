import streamlit as st

from frontend.controls import render_controls
from frontend.map_view import render_forest_map
from frontend.analytics import render_analytics
from frontend.simulation_panel import render_simulation_panel


st.set_page_config(
    page_title="FIRELINE | Command Center",
    page_icon="🔥",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Orbitron:wght@500;600;700;800&family=Inter:wght@400;500;600;700;800&display=swap');

.stApp {
    background:
        radial-gradient(circle at 15% 5%, #12351e 0%, transparent 30%),
        linear-gradient(135deg, #06110b, #091a10 55%, #06100b);
    color: #e8f5ec;
    font-family: 'Inter', sans-serif;
}

header[data-testid="stHeader"] { background: transparent; }

section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0b2113, #07130c);
    border-right: 1px solid #1c5930;
}

h1, h2, h3 { color: #e8f5ec !important; }

.hero {
    padding: 28px 30px;
    border: 1px solid #246b3c;
    border-radius: 18px;
    background: linear-gradient(115deg, #102e1b, #0b1d12 65%, #172b16);
    box-shadow: 0 0 28px rgba(44, 210, 99, 0.10);
    margin-bottom: 22px;
}

.hero-title {
    font-family: 'Orbitron', sans-serif;
    font-size: clamp(30px, 4vw, 48px);
    font-weight: 800;
    letter-spacing: 4px;
    color: #55f28b;
    margin: 0;
}

.hero-subtitle {
    color: #a8c9b2;
    letter-spacing: 2px;
    font-size: 12px;
    margin-top: 8px;
}

.status-online {
    display: inline-block;
    color: #58f28c;
    border: 1px solid #25894a;
    background: #10351e;
    padding: 7px 13px;
    border-radius: 30px;
    font-size: 12px;
    font-weight: 700;
    letter-spacing: 1px;
}

.live-dot {
    display: inline-block;
    width: 8px;
    height: 8px;
    background: #4cff88;
    border-radius: 50%;
    margin-right: 7px;
    box-shadow: 0 0 10px #4cff88;
}

.section-label {
    color: #67e994;
    font-family: 'Orbitron', sans-serif;
    font-size: 13px;
    letter-spacing: 2px;
    border-bottom: 1px solid #214d30;
    padding-bottom: 10px;
    margin: 22px 0 15px 0;
}

div[data-testid="stMetric"] {
    background: linear-gradient(145deg, #10271a, #0a1910);
    border: 1px solid #245438;
    border-radius: 13px;
    padding: 16px;
    box-shadow: 0 4px 16px rgba(0,0,0,0.18);
}

div[data-testid="stMetricLabel"] { color: #9bbba5; }
div[data-testid="stMetricValue"] { color: #62ed91; }
div[data-testid="stMetricDelta"] { color: #a6d9b4; }

div[data-testid="stButton"] button {
    background: linear-gradient(90deg, #16783b, #24b85c);
    color: white;
    border: 1px solid #54e989;
    border-radius: 9px;
    font-weight: 700;
}

div[data-testid="stButton"] button:hover {
    background: linear-gradient(90deg, #219c4e, #35d875);
    border-color: #8affad;
    color: white;
}

div[data-testid="stAlert"] { border-radius: 10px; }

.footer {
    text-align: center;
    color: #789783;
    font-size: 11px;
    letter-spacing: 1px;
    padding: 24px 0 8px 0;
}

div[data-testid="stTabs"] button { color: #b9d7c1; }

div[data-testid="stTabs"] button[aria-selected="true"] {
    color: #5cf08e;
}
</style>
""", unsafe_allow_html=True)


# SIDEBAR CONTROLS
settings = render_controls()

temperature = settings["temperature"]
humidity = settings["humidity"]
wind_speed = settings["wind_speed"]
wind_direction = settings["wind_direction"]
status = settings["status"]


# HEADER
st.markdown("""
<div class="hero">
    <div class="hero-title">🔥 FIRELINE</div>
    <div class="hero-subtitle">
        AUTONOMOUS WILDFIRE SIMULATION & CONTAINMENT INTELLIGENCE
    </div>
    <br>
    <span class="status-online">
        <span class="live-dot"></span> COMMAND CENTER ONLINE
    </span>
</div>
""", unsafe_allow_html=True)


# SYSTEM OVERVIEW
st.markdown(
    '<div class="section-label">⚙️ SYSTEM OVERVIEW</div>',
    unsafe_allow_html=True
)

status_col1, status_col2, status_col3 = st.columns(3)

with status_col1:
    st.metric("🟢 SYSTEM STATUS", "ONLINE")

with status_col2:
    st.metric("🌲 FOREST GRID", "64 × 64")

with status_col3:
    st.metric("📡 TOTAL CELLS", "4,096")


# ENVIRONMENTAL CONDITIONS
st.markdown(
    '<div class="section-label">🌦️ ENVIRONMENTAL CONDITIONS</div>',
    unsafe_allow_html=True
)

env1, env2, env3, env4 = st.columns(4)

with env1:
    st.metric("🌡️ TEMPERATURE", f"{temperature} °C")

with env2:
    st.metric("💧 HUMIDITY", f"{humidity}%")

with env3:
    st.metric("💨 WIND SPEED", f"{wind_speed} km/h")

with env4:
    st.metric("🧭 WIND DIRECTION", wind_direction)


# FOREST MAP
st.markdown(
    '<div class="section-label">🗺️ FOREST INTELLIGENCE MAP</div>',
    unsafe_allow_html=True
)

risk = render_forest_map(
    temperature,
    humidity,
    wind_speed
)


# THREAT INTELLIGENCE
st.markdown(
    '<div class="section-label">🚨 THREAT INTELLIGENCE</div>',
    unsafe_allow_html=True
)

low = int((risk < 40).sum())
moderate = int(((risk >= 40) & (risk < 60)).sum())
high = int(((risk >= 60) & (risk < 80)).sum())
critical = int((risk >= 80).sum())

m1, m2, m3, m4 = st.columns(4)

with m1:
    st.metric("🟢 LOW RISK", f"{low:,}")

with m2:
    st.metric("🟡 MODERATE RISK", f"{moderate:,}")

with m3:
    st.metric("🟠 HIGH RISK", f"{high:,}")

with m4:
    st.metric("🔴 CRITICAL RISK", f"{critical:,}")


total_high = high + critical
average_risk = float(risk.mean())

st.markdown("---")

summary1, summary2 = st.columns(2)

with summary1:
    st.metric(
        "⚠️ HIGH / CRITICAL CELLS",
        f"{total_high:,}",
        f"{(total_high / 4096) * 100:.1f}% of forest grid"
    )

with summary2:
    st.metric(
        "📊 AVERAGE RISK SCORE",
        f"{average_risk:.1f}/100"
    )


# ANALYTICS
st.markdown(
    '<div class="section-label">📈 ANALYTICS & INSIGHTS</div>',
    unsafe_allow_html=True
)

render_analytics(
    risk,
    temperature,
    humidity,
    wind_speed
)


# PS1 MISSION PANEL
# Run before response intelligence so updated session state is available.
render_simulation_panel(settings)


# RESPONSE INTELLIGENCE
st.markdown(
    '<div class="section-label">🚒 RESPONSE INTELLIGENCE</div>',
    unsafe_allow_html=True
)

allocation_data = st.session_state.get("ps1_allocations")
mission_results = st.session_state.get("ps1_results")

if allocation_data is not None and mission_results:
    allocation_rows = allocation_data.get("allocations", [])
    failed_units = allocation_data.get("failed_units", [])
    unassigned_zones = allocation_data.get("unassigned_zones", [])

    response1, response2, response3 = st.columns(3)

    with response1:
        st.metric(
            "🚒 ASSIGNED UNITS",
            len(allocation_rows),
            "From completed PS1 mission"
        )

    with response2:
        st.metric(
            "⚠️ FAILED UNITS",
            len(failed_units)
        )

    with response3:
        st.metric(
            "📍 UNASSIGNED ZONES",
            len(unassigned_zones)
        )

    st.caption(
        "Values are taken from the latest PS1 simulation allocation results."
    )

else:
    response1, response2, response3 = st.columns(3)

    with response1:
        st.metric("🚒 ASSIGNED UNITS", "—", "Run PS1 mission")

    with response2:
        st.metric("⚠️ FAILED UNITS", "—")

    with response3:
        st.metric("📍 UNASSIGNED ZONES", "—")

    st.info("Run the PS1 mission to populate actual resource deployment metrics.")


st.info(
    "ℹ️ FIRELINE uses synthetic environmental and forest data. "
    "It is an educational simulation, not a real-world wildfire detection "
    "or emergency-response system."
)


# FOOTER
st.markdown("""
<div class="footer">
    FIRELINE • AUTONOMOUS WILDFIRE INTELLIGENCE • HACKATHON PROTOTYPE
</div>
""", unsafe_allow_html=True)
