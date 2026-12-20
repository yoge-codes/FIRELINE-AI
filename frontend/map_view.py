
import streamlit as st
import numpy as np
import plotly.graph_objects as go

from backend.simulation_manager import get_forest_data


# =========================================================
# FIRELINE VISUAL THEME
# =========================================================

BACKGROUND = "#07130c"

TERRAIN_COLORS = [
    [0.00, "#102f25"],
    [0.20, "#185438"],
    [0.40, "#28784a"],
    [0.60, "#579653"],
    [0.80, "#a0a65b"],
    [1.00, "#d1bd83"],
]

RISK_COLORS = [
    [0.00, "#22c55e"],
    [0.40, "#a3e635"],
    [0.60, "#facc15"],
    [0.80, "#f97316"],
    [1.00, "#ef4444"],
]

FIRE_COLORS = [
    [0.00, "#174D32"],
    [0.33, "#174D32"],
    [0.34, "#FF9D36"],
    [0.66, "#FF9D36"],
    [0.67, "#626B78"],
    [1.00, "#626B78"],
]


# =========================================================
# LOAD AND VALIDATE FOREST DATA
# =========================================================

def load_forest_data():

    forest = get_forest_data()

    required = ["row", "col", "elevation", "fire_risk"]

    for field in required:
        if field not in forest:
            raise ValueError(f"Missing forest field: {field}")

    x = np.asarray(forest["col"], dtype=float)
    y = np.asarray(forest["row"], dtype=float)

    terrain = np.asarray(forest["elevation"], dtype=float)
    risk = np.asarray(forest["fire_risk"], dtype=float)

    expected = (64, 64)

    for name, array in [
        ("X coordinates", x),
        ("Y coordinates", y),
        ("Elevation", terrain),
        ("Risk", risk),
    ]:
        if array.shape != expected:
            raise ValueError(
                f"{name} must have shape {expected}, "
                f"received {array.shape}"
            )

        if not np.isfinite(array).all():
            raise ValueError(f"Invalid values in {name}.")

    if np.any((risk < 0) | (risk > 100)):
        raise ValueError("Risk must be between 0 and 100.")

    return x, y, terrain, risk


# =========================================================
# LOAD PS1 SIMULATION SNAPSHOTS
# =========================================================

def get_ps1_grids():

    results = st.session_state.get("ps1_results") or []

    grids = []

    for item in results:

        if not isinstance(item, dict):
            continue

        if "grid" not in item:
            continue

        try:
            grid = np.asarray(item["grid"], dtype=int)
        except (TypeError, ValueError):
            continue

        if grid.ndim != 2:
            continue

        if not np.isin(grid, [0, 1, 2]).all():
            continue

        grids.append({
            "step": item.get("step", len(grids) + 1),
            "grid": grid,
        })

    return grids


def get_aligned_grids(grids, expected_shape):

    return [
        item for item in grids
        if item["grid"].shape == expected_shape
    ]


# =========================================================
# EXTRACT FIRE COORDINATES
# =========================================================

def get_grid_points(grid):

    grid = np.asarray(grid)

    burning_rows, burning_cols = np.where(grid == 1)
    burned_rows, burned_cols = np.where(grid == 2)

    return (
        burning_cols,
        burning_rows,
        burned_cols,
        burned_rows,
    )


# =========================================================
# ANIMATION CONTROLS
# =========================================================

def add_animation_controls(fig, frame_count):

    if frame_count == 0:
        return fig

    slider_steps = []

    for index in range(frame_count):

        slider_steps.append({
            "args": [
                [str(index)],
                {
                    "frame": {
                        "duration": 450,
                        "redraw": True,
                    },
                    "mode": "immediate",
                    "transition": {
                        "duration": 150,
                    },
                },
            ],
            "label": str(index + 1),
            "method": "animate",
        })

    fig.update_layout(

        updatemenus=[
            {
                "type": "buttons",
                "showactive": False,
                "direction": "left",
                "x": 0.05,
                "y": 1.15,

                "buttons": [

                    {
                        "label": "▶ PLAY FIRE",
                        "method": "animate",
                        "args": [
                            None,
                            {
                                "frame": {
                                    "duration": 450,
                                    "redraw": True,
                                },
                                "fromcurrent": True,
                                "transition": {
                                    "duration": 150,
                                },
                            },
                        ],
                    },

                    {
                        "label": "⏸ PAUSE",
                        "method": "animate",
                        "args": [
                            [None],
                            {
                                "frame": {
                                    "duration": 0,
                                    "redraw": False,
                                },
                                "mode": "immediate",
                                "transition": {
                                    "duration": 0,
                                },
                            },
                        ],
                    },

                ],
            }
        ],

        sliders=[
            {
                "active": 0,
                "x": 0.05,
                "y": 1.06,
                "len": 0.90,

                "currentvalue": {
                    "prefix": "🔥 SIMULATION STEP: ",
                },

                "steps": slider_steps,
            }
        ],
    )

    return fig


# =========================================================
# 1. 3D FOREST TERRAIN
# =========================================================

def create_3d_terrain(x, y, terrain, risk, grids):

    fig = go.Figure()

    # Terrain surface
    fig.add_trace(
        go.Surface(
            x=x,
            y=y,
            z=terrain,

            surfacecolor=terrain,
            colorscale=TERRAIN_COLORS,

            showscale=True,

            colorbar={
                "title": "ELEVATION",
            },

            lighting={
                "ambient": 0.45,
                "diffuse": 0.9,
                "roughness": 0.8,
                "specular": 0.25,
            },

            contours={
                "z": {
                    "show": True,
                    "usecolormap": True,
                    "highlightcolor": "#d9fbe2",
                    "width": 2,
                }
            },

            name="Terrain",
        )
    )

    # Illustrative tree markers
    tree_rows = np.arange(2, 62, 4)
    tree_cols = np.arange(2, 62, 4)

    tree_x, tree_y = np.meshgrid(tree_cols, tree_rows)

    tree_x = tree_x.flatten()
    tree_y = tree_y.flatten()

    tree_z = terrain[
        tree_y.astype(int),
        tree_x.astype(int),
    ]

    fig.add_trace(
        go.Scatter3d(
            x=tree_x,
            y=tree_y,
            z=tree_z + 2,

            mode="markers",

            marker={
                "size": 5,
                "color": "#36b85b",
                "opacity": 0.85,
                "symbol": "diamond",
            },

            name="🌲 Illustrative Trees",
            hoverinfo="skip",
        )
    )

    # Static high-risk markers
    risk_rows, risk_cols = np.where(risk >= 60)

    fig.add_trace(
        go.Scatter3d(
            x=risk_cols,
            y=risk_rows,
            z=terrain[risk_rows, risk_cols] + 2,

            mode="markers",

            marker={
                "size": 3,
                "color": risk[risk_rows, risk_cols],
                "colorscale": RISK_COLORS,
                "cmin": 0,
                "cmax": 100,
                "opacity": 0.8,
            },

            name="⚠️ High Risk",
        )
    )

    # Burning cells
    fig.add_trace(
        go.Scatter3d(
            x=[],
            y=[],
            z=[],

            mode="markers",

            marker={
                "size": 8,
                "color": "#ff6b00",
                "symbol": "circle",
                "opacity": 1,
                "line": {
                    "color": "#ffdd55",
                    "width": 2,
                },
            },

            name="🔥 Burning",
        )
    )

    # Burned cells
    fig.add_trace(
        go.Scatter3d(
            x=[],
            y=[],
            z=[],

            mode="markers",

            marker={
                "size": 4,
                "color": "#777777",
                "opacity": 0.8,
            },

            name="⬛ Burned",
        )
    )

    # Only matching grids can be overlaid
    aligned = get_aligned_grids(grids, terrain.shape)

    frames = []

    for index, item in enumerate(aligned):

        bx, by, dx, dy = get_grid_points(item["grid"])

        pulse_size = 8 if index % 2 == 0 else 11

        frames.append(
            go.Frame(
                name=str(index),

                data=[
                    go.Scatter3d(
                        x=bx,
                        y=by,
                        z=terrain[by, bx] + 3,

                        marker={
                            "size": pulse_size,
                        },
                    ),

                    go.Scatter3d(
                        x=dx,
                        y=dy,
                        z=terrain[dy, dx] + 1,
                    ),
                ],

                traces=[3, 4],
            )
        )

    fig.frames = frames

    fig.update_layout(

        title="🌲 FIRELINE | 3D FOREST DIGITAL TERRAIN",

        height=700,

        template="plotly_dark",

        paper_bgcolor=BACKGROUND,
        plot_bgcolor=BACKGROUND,

        margin={
            "l": 0,
            "r": 20,
            "t": 110,
            "b": 0,
        },

        scene={

            "bgcolor": BACKGROUND,

            "xaxis_title": "FOREST X",
            "yaxis_title": "FOREST Y",
            "zaxis_title": "ELEVATION",

            "aspectratio": {
                "x": 1,
                "y": 1,
                "z": 0.45,
            },

            "camera": {
                "eye": {
                    "x": 1.65,
                    "y": -1.75,
                    "z": 1.4,
                }
            },
        },

        legend={
            "orientation": "h",
            "y": -0.05,
        },
    )

    add_animation_controls(fig, len(frames))

    return fig


# =========================================================
# 2. 2D ELEVATION MAP
# =========================================================

def create_2d_elevation(x, y, terrain, grids):

    fig = go.Figure()

    fig.add_trace(
        go.Heatmap(
            x=x[0],
            y=y[:, 0],
            z=terrain,

            colorscale=TERRAIN_COLORS,

            colorbar={
                "title": "ELEVATION",
            },

            name="Elevation",
        )
    )

    fig.add_trace(
        go.Contour(
            x=x[0],
            y=y[:, 0],
            z=terrain,

            showscale=False,

            contours={
                "coloring": "none",
                "showlabels": True,
            },

            line={
                "color": "#e5f4c5",
                "width": 1,
            },

            name="Elevation Contours",
        )
    )

    fig.add_trace(
        go.Scatter(
            x=[],
            y=[],

            mode="markers",

            marker={
                "color": "#ff6b00",
                "size": 9,
                "symbol": "circle",
                "line": {
                    "color": "#ffdd55",
                    "width": 2,
                },
            },

            name="🔥 Burning",
        )
    )

    fig.add_trace(
        go.Scatter(
            x=[],
            y=[],

            mode="markers",

            marker={
                "color": "#777777",
                "size": 5,
            },

            name="⬛ Burned",
        )
    )

    aligned = get_aligned_grids(grids, terrain.shape)

    frames = []

    for index, item in enumerate(aligned):

        bx, by, dx, dy = get_grid_points(item["grid"])

        pulse_size = 9 if index % 2 == 0 else 12

        frames.append(
            go.Frame(
                name=str(index),

                data=[
                    go.Scatter(
                        x=bx,
                        y=by,

                        marker={
                            "size": pulse_size,
                        },
                    ),

                    go.Scatter(
                        x=dx,
                        y=dy,
                    ),
                ],

                traces=[2, 3],
            )
        )

    fig.frames = frames

    fig.update_layout(

        title="🏞️ 2D TERRAIN ELEVATION",

        height=580,

        template="plotly_dark",

        paper_bgcolor=BACKGROUND,
        plot_bgcolor=BACKGROUND,

        xaxis_title="FOREST X",
        yaxis_title="FOREST Y",

        yaxis={
            "autorange": "reversed",
            "scaleanchor": "x",
            "scaleratio": 1,
        },

        margin={
            "l": 35,
            "r": 20,
            "t": 110,
            "b": 35,
        },
    )

    add_animation_controls(fig, len(frames))

    return fig


# =========================================================
# 3. 2D RISK HEATMAP
# =========================================================

def create_risk_heatmap(risk, grids):

    fig = go.Figure()

    fig.add_trace(
        go.Heatmap(
            z=risk,

            x=np.arange(64),
            y=np.arange(64),

            colorscale=RISK_COLORS,

            zmin=0,
            zmax=100,

            colorbar={
                "title": "RISK SCORE",
            },

            name="Risk",
        )
    )

    fig.add_trace(
        go.Scatter(
            x=[],
            y=[],

            mode="markers",

            marker={
                "color": "#ff6b00",
                "size": 9,
                "symbol": "circle",
                "line": {
                    "color": "#ffdd55",
                    "width": 2,
                },
            },

            name="🔥 Burning",
        )
    )

    fig.add_trace(
        go.Scatter(
            x=[],
            y=[],

            mode="markers",

            marker={
                "color": "#777777",
                "size": 5,
            },

            name="⬛ Burned",
        )
    )

    aligned = get_aligned_grids(grids, risk.shape)

    frames = []

    for index, item in enumerate(aligned):

        bx, by, dx, dy = get_grid_points(item["grid"])

        pulse_size = 9 if index % 2 == 0 else 12

        frames.append(
            go.Frame(
                name=str(index),

                data=[
                    go.Scatter(
                        x=bx,
                        y=by,

                        marker={
                            "size": pulse_size,
                        },
                    ),

                    go.Scatter(
                        x=dx,
                        y=dy,
                    ),
                ],

                traces=[1, 2],
            )
        )

    fig.frames = frames

    fig.update_layout(

        title="🔥 2D FOREST RISK HEATMAP",

        height=580,

        template="plotly_dark",

        paper_bgcolor=BACKGROUND,
        plot_bgcolor=BACKGROUND,

        xaxis_title="FOREST X",
        yaxis_title="FOREST Y",

        yaxis={
            "autorange": "reversed",
            "scaleanchor": "x",
            "scaleratio": 1,
        },

        margin={
            "l": 35,
            "r": 20,
            "t": 110,
            "b": 35,
        },
    )

    add_animation_controls(fig, len(frames))

    return fig


# =========================================================
# 4. PS1 SIMULATION GRID
# =========================================================

def create_simulation_grid(grids):

    fig = go.Figure()

    if grids:
        first_grid = grids[0]["grid"]
    else:
        first_grid = np.zeros((64, 64), dtype=int)

    fig.add_trace(
        go.Heatmap(
            z=first_grid,

            colorscale=FIRE_COLORS,

            zmin=0,
            zmax=2,

            showscale=False,

            hovertemplate=(
                "Row: %{y}<br>"
                "Column: %{x}<br>"
                "State: %{z}"
                "<extra></extra>"
            ),

            name="Simulation Grid",
        )
    )

    frames = []

    for index, item in enumerate(grids):

        frames.append(
            go.Frame(
                name=str(index),

                data=[
                    go.Heatmap(
                        z=item["grid"],

                        colorscale=FIRE_COLORS,

                        zmin=0,
                        zmax=2,

                        showscale=False,
                    )
                ],

                traces=[0],
            )
        )

    fig.frames = frames

    fig.update_layout(

        title="🚒 PS1 FIRE SPREAD SIMULATION",

        height=580,

        template="plotly_dark",

        paper_bgcolor=BACKGROUND,
        plot_bgcolor=BACKGROUND,

        xaxis_title="GRID COLUMN",
        yaxis_title="GRID ROW",

        yaxis={
            "autorange": "reversed",
        },

        margin={
            "l": 25,
            "r": 20,
            "t": 110,
            "b": 35,
        },
    )

    add_animation_controls(fig, len(frames))

    return fig


# =========================================================
# MAIN FOREST VISUALIZATION
# =========================================================

def render_forest_map():

    st.markdown("### 🌲 FIRELINE FOREST DIGITAL TWIN")

    st.caption(
        "🛰️ 64 x 64 GRID | 🏞️ TERRAIN | 🔥 RISK "
        "| 🚒 PS1 FIRE SIMULATION"
    )

    x, y, terrain, risk = load_forest_data()

    # Risk distribution
    low = int(np.sum(risk < 40))
    moderate = int(np.sum((risk >= 40) & (risk < 60)))
    high = int(np.sum((risk >= 60) & (risk < 80)))
    critical = int(np.sum(risk >= 80))

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("🟢 LOW RISK", f"{low:,}")
    c2.metric("🟡 MODERATE", f"{moderate:,}")
    c3.metric("🟠 HIGH RISK", f"{high:,}")
    c4.metric("🔴 CRITICAL RISK", f"{critical:,}")

    grids = get_ps1_grids()

    if grids:

        st.success(
            f"🔥 {len(grids)} PS1 simulation snapshots available. "
            "Use PLAY FIRE to view the animation."
        )

    else:

        st.info(
            "Run the PS1 mission to load fire animation snapshots."
        )

    # Four visualization tabs
    tabs = st.tabs([
        "🌲 3D FOREST TERRAIN",
        "🏞️ 2D ELEVATION MAP",
        "🔥 2D RISK HEATMAP",
        "🚒 PS1 SIMULATION GRID",
    ])

    # TAB 1: 3D TERRAIN
    with tabs[0]:

        st.caption(
            "Explore the 3D terrain using rotation and zoom. "
            "Fire markers appear when matching PS1 snapshots are available."
        )

        st.plotly_chart(
            create_3d_terrain(x, y, terrain, risk, grids),

            width="stretch",

            config={
                "scrollZoom": True,
                "displayModeBar": True,
                "responsive": True,
            },
        )

    # TAB 2: ELEVATION MAP
    with tabs[1]:

        st.caption(
            "Elevation shading, contour lines and animated fire overlay."
        )

        st.plotly_chart(
            create_2d_elevation(x, y, terrain, grids),

            width="stretch",

            config={
                "scrollZoom": True,
                "displayModeBar": True,
                "responsive": True,
            },
        )

    # TAB 3: RISK HEATMAP
    with tabs[2]:

        st.caption(
            "🟢 Green = Low | 🟡 Yellow = Moderate | "
            "🟠 Orange = High | 🔴 Red = Critical"
        )

        st.plotly_chart(
            create_risk_heatmap(risk, grids),

            width="stretch",

            config={
                "scrollZoom": True,
                "displayModeBar": True,
                "responsive": True,
            },
        )

    # TAB 4: PS1 SIMULATION
    with tabs[3]:

        st.caption(
            "🟩 Unburned | 🟧 Burning | ⬛ Burned"
        )

        if grids:

            st.plotly_chart(
                create_simulation_grid(grids),

                width="stretch",

                config={
                    "scrollZoom": True,
                    "displayModeBar": True,
                    "responsive": True,
                },
            )

        else:

            st.warning(
                "No PS1 grid snapshots found. Run the PS1 mission first."
            )

    # FOOTER
    st.caption(
        "ℹ️ Educational visualization using synthetic backend data. "
        "Tree markers are illustrative, not measured tree locations. "
        "This is not a real geographic or emergency-response system."
    )

    return risk
