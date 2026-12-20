
import streamlit as st

from backend.weather_manager import update_weather, reset_weather


DIRECTION_LABELS = {
    "N": "North",
    "NE": "North-East",
    "E": "East",
    "SE": "South-East",
    "S": "South",
    "SW": "South-West",
    "W": "West",
    "NW": "North-West",
}

LABEL_TO_DIRECTION = {
    value: key for key, value in DIRECTION_LABELS.items()
}

DIRECTIONS = list(DIRECTION_LABELS.values())

DEFAULT_SETTINGS = {
    "temperature": 32,
    "humidity": 45,
    "wind_speed": 15,
    "wind_direction": "North",
}


def clear_mission_results():
    """Clear completed mission results."""
    keys = (
        "ps1_results",
        "ps1_events",
        "ps1_allocations",
        "ps1_comparison",
        "ps1_environment",
    )

    for key in keys:
        st.session_state.pop(key, None)

    st.session_state["fireline_status"] = "Ready"


def sync_weather():
    """Synchronize sidebar settings with the backend."""
    return update_weather(
        temperature=st.session_state["temperature"],
        humidity=st.session_state["humidity"],
        wind_speed=st.session_state["wind_speed"],
        wind_direction=LABEL_TO_DIRECTION[
            st.session_state["wind_direction"]
        ],
    )


def reset_interface():
    """Restore default environmental settings."""
    reset_weather()

    for key, value in DEFAULT_SETTINGS.items():
        st.session_state[key] = value

    clear_mission_results()


def render_controls():
    """Render environmental controls and mission actions."""

    if "fireline_status" not in st.session_state:
        st.session_state["fireline_status"] = "Ready"

    for key, value in DEFAULT_SETTINGS.items():
        if key not in st.session_state:
            st.session_state[key] = value

    with st.sidebar:
        st.markdown("## 🎛️ COMMAND CENTER")
        st.caption("ENVIRONMENTAL CONFIGURATION")

        st.slider(
            "🌡️ Temperature",
            min_value=10,
            max_value=50,
            format="%d °C",
            key="temperature",
            on_change=sync_weather,
        )

        st.slider(
            "💧 Humidity",
            min_value=0,
            max_value=100,
            format="%d%%",
            key="humidity",
            on_change=sync_weather,
        )

        st.slider(
            "🌬️ Wind Speed",
            min_value=0,
            max_value=60,
            format="%d km/h",
            key="wind_speed",
            on_change=sync_weather,
        )

        st.selectbox(
            "🧭 Wind Direction",
            DIRECTIONS,
            key="wind_direction",
            on_change=sync_weather,
        )

        # Keep backend values synchronized on every render.
        settings = sync_weather()

        st.divider()
        st.markdown("### SIMULATION CONTROLS")

        if st.button(
            "▶ RUN PS1 MISSION",
            use_container_width=True,
            type="primary",
            key="sidebar_run_ps1",
        ):
            st.session_state["ps1_run_requested"] = True

        if st.button(
            "↻ CLEAR MISSION RESULTS",
            use_container_width=True,
            key="sidebar_clear_ps1",
        ):
            clear_mission_results()

        st.button(
            "⟲ RESET ENVIRONMENT",
            use_container_width=True,
            key="sidebar_reset_environment",
            on_click=reset_interface,
        )

        st.caption(
            f"MISSION STATUS: "
            f"{st.session_state['fireline_status'].upper()}"
        )

        st.info(
            "Run PS1 Mission executes the 15-step educational simulation. "
            "Clear Mission Results removes the displayed run. "
            "Reset Environment restores default weather settings."
        )

    return {
        **settings,
        "wind_direction": st.session_state["wind_direction"],
        "status": st.session_state["fireline_status"],
    }
