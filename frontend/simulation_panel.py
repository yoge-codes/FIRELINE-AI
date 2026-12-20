
import streamlit as st
import pandas as pd
import plotly.graph_objects as go

from backend.ps1_simulation_manager import SimulationManager
from backend.strategy_comparison import run_baseline, run_adapted


def render_simulation_panel(settings):

    st.markdown("---")
    st.markdown("## PS1 MISSION MONITOR")
    st.caption("THE WIND SHIFT | Synthetic educational simulation")

    st.info(
        "Synthetic educational scenario only. "
        "This system does not predict real wildfires or provide "
        "real-world emergency-response decisions."
    )

    # Initialize session state
    if "ps1_results" not in st.session_state:
        st.session_state.ps1_results = None

    if "ps1_events" not in st.session_state:
        st.session_state.ps1_events = None

    if "ps1_allocations" not in st.session_state:
        st.session_state.ps1_allocations = None

    if "ps1_comparison" not in st.session_state:
        st.session_state.ps1_comparison = None

    if "ps1_environment" not in st.session_state:
        st.session_state.ps1_environment = None

    # Read current environmental settings
    temperature = settings["temperature"]
    humidity = settings["humidity"]
    wind_speed = settings["wind_speed"]
    wind_direction = settings["wind_direction"]

    environment = {
        "temperature": temperature,
        "humidity": humidity,
        "wind_speed": wind_speed,
        "wind_direction": wind_direction
    }

    col1, col2 = st.columns([3, 1])

    with col1:
        st.markdown("### Mission: Dynamic Environmental Escalation")
        st.write(
            "15 simulation steps with a wind shift, unit failure, "
            "secondary ignition and resource reallocation."
        )

    with col2:
        run_button = st.button(
            "RUN PS1 MISSION",
            width="stretch",
            type="primary",
            key="main_run_ps1",
        ) or st.session_state.pop("ps1_run_requested", False)

    # Run mission
    if run_button:
        st.session_state["fireline_status"] = "Running"

        try:
            with st.spinner("Running PS1 simulation..."):

                manager = SimulationManager(
                    grid_size=64,
                    temperature=temperature,
                    humidity=humidity,
                    wind_speed=wind_speed,
                    wind_direction=wind_direction
                )

                results = manager.run_simulation(total_steps=15)

                st.session_state.ps1_results = results
                st.session_state.ps1_events = manager.event_history
                st.session_state.ps1_allocations = manager.allocations
                st.session_state.ps1_environment = environment.copy()

                baseline = run_baseline(
                    total_steps=15,
                    **environment
                )

                adapted = run_adapted(
                    total_steps=15,
                    **environment
                )

                st.session_state.ps1_comparison = {
                    "baseline": baseline,
                    "adapted": adapted
                }

            st.session_state["fireline_status"] = "Completed"
            st.session_state.pop("ps1_grid_step", None)

            st.success("PS1 mission and comparison completed.")
            st.rerun()

        except Exception as error:
            st.session_state["fireline_status"] = "Error"
            st.error(f"Simulation error: {error}")
            return

    results = st.session_state.ps1_results

    if results is None:
        st.warning("Press RUN PS1 MISSION to start.")
        return

    # Final simulation data
    final_result = results[-1]
    fire = final_result["fire"]
    risk = final_result["risk"]

    mission_environment = st.session_state.ps1_environment or environment

    # Starting environment
    st.markdown("### MISSION STARTING ENVIRONMENT")

    e1, e2, e3, e4 = st.columns(4)

    e1.metric("Temperature", f'{mission_environment["temperature"]} C')
    e2.metric("Humidity", f'{mission_environment["humidity"]}%')
    e3.metric("Wind Speed", f'{mission_environment["wind_speed"]} km/h')
    e4.metric("Wind Direction", mission_environment["wind_direction"])

    st.caption(
        "These are the settings captured when RUN PS1 MISSION was pressed."
    )

    # Final status
    st.markdown("### FINAL SIMULATION STATUS")

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Simulation Steps", final_result["step"])
    c2.metric("Affected Cells", fire["total_affected"])
    c3.metric("Burning Cells", fire["burning_cells"])
    c4.metric("Fire Fronts", fire["fire_fronts"])

    # Final environmental conditions
    st.markdown("### FINAL ENVIRONMENTAL CONDITIONS")

    c1, c2, c3 = st.columns(3)

    c1.metric("Wind Direction", final_result["wind_direction"])
    c2.metric("Wind Speed", f'{final_result["wind_speed"]} km/h')
    c3.metric("Average Risk", risk["average_risk"])

    # Simulation progression chart
    st.markdown("### SIMULATION PROGRESSION")

    chart_df = pd.DataFrame({
        "Step": [item["step"] for item in results],
        "Burning Cells": [
            item["fire"]["burning_cells"] for item in results
        ],
        "Burned Cells": [
            item["fire"]["burned_cells"] for item in results
        ],
        "Total Affected": [
            item["fire"]["total_affected"] for item in results
        ]
    }).set_index("Step")

    fig = go.Figure()

    for column in chart_df.columns:
        fig.add_trace(
            go.Scatter(
                x=chart_df.index,
                y=chart_df[column],
                mode="lines+markers",
                name=column
            )
        )

    fig.update_layout(
        title="Simulation Progression",
        xaxis_title="Simulation Step",
        yaxis_title="Number of Cells",
        yaxis=dict(rangemode="tozero"),
        height=380,
        template="plotly_dark"
    )

    st.plotly_chart(fig, width="stretch")

    # Event timeline
    st.markdown("### EVENT TIMELINE")

    event_descriptions = {
        "WIND_SHIFT": "Wind direction and speed changed",
        "UNIT_FAILURE": "Firefighting unit became unavailable",
        "SECONDARY_IGNITION": "Additional synthetic ignition introduced"
    }

    events = st.session_state.ps1_events or []

    if events:
        event_rows = []

        for event in events:
            event_type = event.get("event_type", "Unknown")

            event_rows.append({
                "Step": event.get("step", "N/A"),
                "Event": event_type.replace("_", " "),
                "Description": event_descriptions.get(
                    event_type, "Scenario event processed"
                ),
                "Status": event.get("status", "Unknown")
            })

        st.dataframe(
            pd.DataFrame(event_rows),
            width="stretch",
            hide_index=True
        )

    # Resource allocation
    st.markdown("### RESOURCE ALLOCATION")

    allocation_data = st.session_state.ps1_allocations or {}
    allocation_rows = allocation_data.get("allocations", [])

    if allocation_rows:

        allocation_df = pd.DataFrame([
            {
                "Unit": item.get("unit", "N/A"),
                "Assigned Zone": item.get("fire_zone", "N/A"),
                "Risk Category": item.get("risk", "N/A"),
                "Capacity (synthetic)": item.get("water_capacity", 0),
                "Grid Distance": item.get("distance", 0)
            }
            for item in allocation_rows
        ])

        st.dataframe(
            allocation_df,
            width="stretch",
            hide_index=True
        )

    else:
        st.warning("No resource allocation data available.")

    failed_units = allocation_data.get("failed_units", [])

    c1, c2, c3 = st.columns(3)

    c1.metric("Assigned Units", len(allocation_rows))
    c2.metric("Failed Units", len(failed_units))
    c3.metric(
        "Unassigned Zones",
        len(allocation_data.get("unassigned_zones", []))
    )

    if failed_units:
        st.warning("Failed units: " + ", ".join(failed_units))

    # Final risk summary
    st.markdown("### FINAL RISK SUMMARY")

    risk_cols = st.columns(4)

    risk_cols[0].metric("Average", risk["average_risk"])
    risk_cols[1].metric("Maximum", risk["maximum_risk"])
    risk_cols[2].metric("Minimum", risk["minimum_risk"])
    risk_cols[3].metric(
        "High / Critical Cells",
        risk["high_critical_cells"]
    )

    risk_table = pd.DataFrame(
        list(risk["risk_categories"].items()),
        columns=["Risk Category", "Cell Count"]
    )

    st.dataframe(
        risk_table,
        width="stretch",
        hide_index=True
    )

    # Baseline vs adapted comparison
    st.markdown("### BASELINE VS ADAPTED SCENARIO")

    comparison = st.session_state.ps1_comparison

    if comparison:

        baseline = comparison["baseline"]
        adapted = comparison["adapted"]

        comparison_df = pd.DataFrame([
            {
                "Metric": "Total Affected Cells",
                "Baseline": baseline["fire"]["total_affected"],
                "Adapted": adapted["fire"]["total_affected"]
            },
            {
                "Metric": "Burning Cells",
                "Baseline": baseline["fire"]["burning_cells"],
                "Adapted": adapted["fire"]["burning_cells"]
            },
            {
                "Metric": "Fire Fronts",
                "Baseline": baseline["fire"]["fire_fronts"],
                "Adapted": adapted["fire"]["fire_fronts"]
            },
            {
                "Metric": "Average Risk",
                "Baseline": baseline["risk"]["average_risk"],
                "Adapted": adapted["risk"]["average_risk"]
            },
            {
                "Metric": "High / Critical Cells",
                "Baseline": baseline["risk"]["high_critical_cells"],
                "Adapted": adapted["risk"]["high_critical_cells"]
            }
        ])

        st.dataframe(
            comparison_df,
            width="stretch",
            hide_index=True
        )

        st.caption(
            f'Both strategies started with: '
            f'{mission_environment["temperature"]} C | '
            f'{mission_environment["humidity"]}% humidity | '
            f'{mission_environment["wind_direction"]} '
            f'{mission_environment["wind_speed"]} km/h.'
        )

        st.warning(
            "Baseline runs without the injected PS1 events. "
            "Adapted includes the wind shift and secondary ignition. "
            "These results compare different scenario conditions after "
            "the shared starting environment; they do not prove improved "
            "fire suppression or containment."
        )

        metrics = adapted["deployment_metrics"]

        st.markdown("#### RESOURCE DEPLOYMENT METRICS")

        m1, m2, m3 = st.columns(3)

        m1.metric(
            "Allocation Coverage",
            f'{metrics["allocation_coverage_percent"]}%'
        )
        m2.metric(
            "Assigned Capacity",
            metrics["assigned_water_capacity"]
        )
        m3.metric(
            "Average Grid Distance",
            metrics["average_grid_distance"]
        )

        st.caption(metrics["note"])

    st.caption(
        "All fire statistics, risk scores, grid distances and resource "
        "assignments are synthetic model outputs. Resource assignments "
        "do not modify fire spread or establish containment effectiveness."
    )
