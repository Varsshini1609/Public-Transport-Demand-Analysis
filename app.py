
import streamlit as st
import pandas as pd
import plotly.express as px

# ==========================================
# 1. PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Chennai Transport Analytics",
    page_icon="🚌",
    layout="wide"
)

# ==========================================
# 2. BLACK AND BLUE THEME
# ==========================================

st.markdown("""
<style>
.stApp,
[data-testid="stAppViewContainer"],
[data-testid="stMain"] {
    background-color: #000000 !important;
    color: #42A5FF !important;
}

.block-container {
    padding-top: 2rem;
}

h1, h2, h3, h4, h5, h6 {
    color: #42A5FF !important;
}

p, label, li {
    color: #42A5FF !important;
}

[data-testid="stMetric"] {
    background-color: #111827 !important;
    padding: 18px !important;
    border-radius: 12px !important;
    border: 1px solid #168BFF !important;
}

[data-testid="stMetric"] * {
    color: #42A5FF !important;
}

[data-testid="stSidebar"] {
    background-color: #080F1C !important;
}

[data-testid="stSidebar"] * {
    color: #42A5FF !important;
}

[data-baseweb="select"] > div {
    background-color: #111827 !important;
    border-color: #168BFF !important;
}

[data-baseweb="select"] * {
    color: #42A5FF !important;
}

[data-testid="stExpander"] {
    background-color: #111827 !important;
    border: 1px solid #168BFF !important;
    border-radius: 10px !important;
}

[data-testid="stAlert"] {
    background-color: #111827 !important;
    border: 1px solid #168BFF !important;
}

[data-testid="stAlert"] * {
    color: #42A5FF !important;
}

hr {
    border-color: #168BFF !important;
}
</style>
""", unsafe_allow_html=True)


# ==========================================
# 3. DASHBOARD TITLE
# ==========================================

st.title("🚌 Chennai Public Transport Analytics")

st.markdown(
    "Demand analysis, scheduled bus activity "
    "and delay analysis for Chennai MTC."
)

st.caption(
    "Source: Chennai MTC GTFS | "
    "Passenger and delay values are simulated."
)

st.divider()


# ==========================================
# 4. LOAD DATASETS
# ==========================================

@st.cache_data
def load_data():

    demand = pd.read_csv(
        "data/processed/demand_analysis.csv"
    )

    routes = pd.read_csv(
        "data/processed/top_routes.csv"
    )

    stops = pd.read_csv(
        "data/processed/top_stops.csv"
    )

    delay = pd.read_csv(
        "data/processed/hourly_delay.csv"
    )

    return demand, routes, stops, delay


try:
    demand, routes, stops, delay = load_data()

except Exception as e:
    st.error(f"Dataset loading error: {e}")
    st.stop()


# ==========================================
# 5. IDENTIFY DATA COLUMNS
# ==========================================

def get_category_and_value(df):

    category = df.columns[0]

    numeric_columns = [
        col for col in df.select_dtypes(include="number").columns
        if col != category
    ]

    if not numeric_columns:
        return category, None

    return category, numeric_columns[0]


route_name, route_value = get_category_and_value(routes)
stop_name, stop_value = get_category_and_value(stops)

if route_value is not None:
    routes[route_value] = pd.to_numeric(
        routes[route_value], errors="coerce"
    )

if stop_value is not None:
    stops[stop_value] = pd.to_numeric(
        stops[stop_value], errors="coerce"
    )

delay_numeric = [
    col for col in delay.select_dtypes(include="number").columns
    if "hour" not in col.lower()
]

delay_value = next(
    (
        col for col in delay_numeric
        if "delay" in col.lower()
    ),
    delay_numeric[0] if delay_numeric else None
)

required_columns = [
    "hour",
    "simulated_passengers",
    "scheduled_stop_visits"
]

missing_columns = [
    col for col in required_columns
    if col not in demand.columns
]

if missing_columns:
    st.error(f"Missing demand columns: {missing_columns}")
    st.stop()

demand["hour_num"] = pd.to_numeric(
    demand["hour"], errors="coerce"
)

delay_hour_column = delay.columns[0]

delay["hour_num"] = pd.to_numeric(
    delay[delay_hour_column], errors="coerce"
)

demand = demand.dropna(subset=["hour_num"]).copy()
delay = delay.dropna(subset=["hour_num"]).copy()

if demand.empty:
    st.error("No valid hourly demand data available.")
    st.stop()


# ==========================================
# 6. SIDEBAR FILTERS
# ==========================================

st.sidebar.title("🎛️ Dashboard Controls")

st.sidebar.subheader("⏰ Hourly Analysis")

min_hour = int(demand["hour_num"].min())
max_hour = int(demand["hour_num"].max())

selected_hours = st.sidebar.slider(
    "Select Hour Range",
    min_value=min_hour,
    max_value=max_hour,
    value=(min_hour, max_hour)
)

demand_filtered = demand[
    demand["hour_num"].between(
        selected_hours[0],
        selected_hours[1]
    )
].copy()

delay_filtered = delay[
    delay["hour_num"].between(
        selected_hours[0],
        selected_hours[1]
    )
].copy()

st.sidebar.divider()

st.sidebar.subheader("🚌 Route Analysis")

route_options = ["All Routes"] + sorted(
    routes[route_name].dropna().astype(str).unique().tolist()
)

selected_route = st.sidebar.selectbox(
    "Choose a Bus Route",
    route_options
)

routes_filtered = routes.copy()

if selected_route != "All Routes":
    routes_filtered = routes[
        routes[route_name].astype(str) == selected_route
    ].copy()


# ==========================================
# 7. COMMON CHART THEME
# ==========================================

dark_layout = {
    "paper_bgcolor": "#000000",
    "plot_bgcolor": "#111827",
    "font": {
        "color": "#42A5FF",
        "size": 12
    },
    "title_font": {
        "color": "#42A5FF",
        "size": 18
    },
    "margin": {
        "l": 35,
        "r": 45,
        "t": 60,
        "b": 40
    },
    "showlegend": False
}


# ==========================================
# 8. TRANSPORT NETWORK OVERVIEW
# ==========================================

st.subheader("📊 Transport Network Overview")

total_visits = demand_filtered[
    "scheduled_stop_visits"
].sum()

average_delay = None

if delay_value is not None and not delay_filtered.empty:
    average_delay = delay_filtered[delay_value].mean()

top_route = "N/A"

if (
    route_value is not None
    and not routes.empty
    and routes[route_value].notna().any()
):
    top_route = str(
        routes.loc[routes[route_value].idxmax(), route_name]
    )

top_stop = "N/A"

if (
    stop_value is not None
    and not stops.empty
    and stops[stop_value].notna().any()
):
    top_stop = str(
        stops.loc[stops[stop_value].idxmax(), stop_name]
    )

c1, c2, c3, c4 = st.columns(4)

c1.metric("Scheduled Stop Visits", f"{total_visits:,.0f}")

c2.metric(
    "Selected Route",
    selected_route if selected_route != "All Routes" else top_route
)

c3.metric("Busiest Scheduled Stop", top_stop)

c4.metric(
    "Average Simulated Delay",
    f"{average_delay:.2f} min" if average_delay is not None else "N/A"
)

st.caption(
    "The hour filter affects hourly visits and delay. "
    "The route filter affects route comparison."
)

st.divider()


# ==========================================
# 9. HOURLY TRANSPORT ANALYSIS
# ==========================================

st.subheader("⏰ Hourly Transport Analysis")

if not demand_filtered.empty:

    c1, c2 = st.columns(2)

    with c1:

        fig = px.line(
            demand_filtered,
            x="hour_num",
            y="simulated_passengers",
            markers=True,
            title="Simulated Passenger Demand by Hour",
            labels={
                "hour_num": "Hour of Day",
                "simulated_passengers": "Estimated Passengers"
            }
        )

        fig.update_traces(
            line=dict(color="#168BFF", width=3),
            marker=dict(color="#42A5FF", size=8)
        )

        fig.update_layout(**dark_layout)
        fig.update_xaxes(
            dtick=1,
            color="#42A5FF",
            gridcolor="#263B55"
        )
        fig.update_yaxes(
            color="#42A5FF",
            gridcolor="#263B55"
        )

        st.plotly_chart(fig, use_container_width=True)

    with c2:

        fig = px.bar(
            demand_filtered,
            x="hour_num",
            y="scheduled_stop_visits",
            title="Scheduled Stop Visits by Hour",
            labels={
                "hour_num": "Hour of Day",
                "scheduled_stop_visits": "Scheduled Stop Visits"
            }
        )

        fig.update_traces(marker_color="#168BFF")

        fig.update_layout(**dark_layout)
        fig.update_xaxes(
            dtick=1,
            color="#42A5FF",
            gridcolor="#263B55"
        )
        fig.update_yaxes(
            color="#42A5FF",
            gridcolor="#263B55"
        )

        st.plotly_chart(fig, use_container_width=True)

else:
    st.info("No hourly data available.")

st.divider()


# ==========================================
# 10. BUS ROUTE ANALYSIS - FIXED
# ==========================================

st.subheader("🚌 Bus Route Analysis")

if route_value is not None and not routes_filtered.empty:

    route_chart_data = routes_filtered.dropna(
        subset=[route_value, route_name]
    ).copy()

    if selected_route == "All Routes":
        route_chart_data = route_chart_data.nlargest(
            10, route_value
        )

        route_title = "Top 10 Busiest Scheduled Routes"

    else:
        route_title = f"Scheduled Activity: {selected_route}"

    route_chart_data = route_chart_data.sort_values(
        route_value,
        ascending=True
    )

    if not route_chart_data.empty:

        fig = px.bar(
            route_chart_data,
            x=route_value,
            y=route_name,
            orientation="h",
            title=route_title,
            text=route_value,
            labels={
                route_name: "Bus Route",
                route_value: "Scheduled Activity"
            }
        )

        fig.update_traces(
            marker=dict(
                color="#168BFF",
                line=dict(color="#42A5FF", width=1)
            ),
            width=0.55,
            textposition="outside",
            textfont=dict(color="#42A5FF", size=11),
            cliponaxis=False
        )

        fig.update_layout(**dark_layout)

        # Apply axis settings separately to avoid duplicate arguments
        fig.update_xaxes(
            title="Scheduled Activity",
            color="#42A5FF",
            gridcolor="#263B55",
            rangemode="tozero"
        )

        fig.update_yaxes(
            title="Bus Route",
            color="#42A5FF",
            gridcolor="#263B55",
            automargin=True
        )

        fig.update_layout(
            height=max(350, len(route_chart_data) * 65 + 100),
            bargap=0.40
        )

        st.plotly_chart(fig, use_container_width=True)

        st.caption(
            "Each horizontal bar represents one bus route. "
            "Longer bars indicate higher scheduled activity."
        )

    else:
        st.info("No valid route activity values available.")

else:
    st.info("No route information available.")

st.divider()


# ==========================================
# 11. BUS STOP ANALYSIS - FIXED
# ==========================================

st.subheader("📍 Busiest Bus Stops")

if stop_value is not None and not stops.empty:

    top_stops = stops.dropna(
        subset=[stop_value, stop_name]
    ).nlargest(
        10, stop_value
    ).sort_values(stop_value)

    if not top_stops.empty:

        fig = px.bar(
            top_stops,
            x=stop_value,
            y=stop_name,
            orientation="h",
            title="Top 10 Busiest Scheduled Stops",
            text=stop_value,
            labels={
                stop_name: "Bus Stop",
                stop_value: "Scheduled Activity"
            }
        )

        fig.update_traces(
            marker=dict(
                color="#168BFF",
                line=dict(color="#42A5FF", width=1)
            ),
            width=0.55,
            textposition="outside",
            textfont=dict(color="#42A5FF"),
            cliponaxis=False
        )

        fig.update_layout(**dark_layout)

        # Apply axes separately
        fig.update_xaxes(
            title="Scheduled Activity",
            color="#42A5FF",
            gridcolor="#263B55",
            rangemode="tozero"
        )

        fig.update_yaxes(
            title="Bus Stop",
            color="#42A5FF",
            gridcolor="#263B55",
            automargin=True
        )

        fig.update_layout(
            height=max(350, len(top_stops) * 60 + 100),
            bargap=0.40
        )

        st.plotly_chart(fig, use_container_width=True)

    else:
        st.info("No valid bus stop activity values available.")

else:
    st.info("No bus stop information available.")

st.divider()


# ==========================================
# 12. SIMULATED DELAY ANALYSIS
# ==========================================

st.subheader("⏱️ Simulated Delay Analysis")

if delay_value is not None and not delay_filtered.empty:

    fig = px.line(
        delay_filtered,
        x="hour_num",
        y=delay_value,
        markers=True,
        title="Average Simulated Delay by Hour",
        labels={
            "hour_num": "Hour of Day",
            delay_value: "Average Delay (Minutes)"
        }
    )

    fig.update_traces(
        line=dict(color="#168BFF", width=3),
        marker=dict(color="#42A5FF", size=8)
    )

    fig.update_layout(**dark_layout)
    fig.update_xaxes(
        dtick=1,
        color="#42A5FF",
        gridcolor="#263B55"
    )
    fig.update_yaxes(
        color="#42A5FF",
        gridcolor="#263B55"
    )

    st.plotly_chart(fig, use_container_width=True)

else:
    st.info("No delay data available.")

st.divider()


# ==========================================
# 13. KEY FINDINGS
# ==========================================

st.subheader("💡 Key Findings")

if not demand_filtered.empty:

    peak_passenger = demand_filtered.loc[
        demand_filtered["simulated_passengers"].idxmax()
    ]

    peak_activity = demand_filtered.loc[
        demand_filtered["scheduled_stop_visits"].idxmax()
    ]

    c1, c2 = st.columns(2)

    with c1:
        st.info(
            f"""
**Peak Estimated Passenger Demand**

Highest estimated demand occurs at
**{int(peak_passenger['hour_num'])}:00**.

Estimated passengers:
**{peak_passenger['simulated_passengers']:,.0f}**
"""
        )

    with c2:
        st.info(
            f"""
**Peak Scheduled Bus Activity**

Highest scheduled activity occurs at
**{int(peak_activity['hour_num'])}:00**.

Scheduled stop visits:
**{peak_activity['scheduled_stop_visits']:,.0f}**
"""
        )

if average_delay is not None:
    st.info(
        f"Average simulated delay for the selected hours: "
        f"**{average_delay:.2f} minutes**."
    )

st.divider()

# ==========================================
# BUS STOP MAP
# ==========================================

st.divider()
st.subheader("📍 Chennai Bus Stop Map")

# Read bus stop location data
map_data = pd.read_csv("data/raw/gtfs/stops.txt")

# Convert coordinates into numeric values
map_data["stop_lat"] = pd.to_numeric(
    map_data["stop_lat"], errors="coerce"
)

map_data["stop_lon"] = pd.to_numeric(
    map_data["stop_lon"], errors="coerce"
)

# Remove invalid locations
map_data = map_data.dropna(
    subset=["stop_lat", "stop_lon"]
)

st.write("Geographical distribution of MTC bus stops.")

# Display map
st.map(
    map_data.rename(
        columns={
            "stop_lat": "latitude",
            "stop_lon": "longitude"
        }
    )[["latitude", "longitude"]]
)

st.caption(
    "Map displays the locations of bus stops from the MTC GTFS dataset."
)



# ==========================================
# 14. RECOMMENDATIONS
# ==========================================

st.subheader("📌 Data-Based Recommendations")

if not demand_filtered.empty:

    peak_hour = int(
        demand_filtered.loc[
            demand_filtered["simulated_passengers"].idxmax(),
            "hour_num"
        ]
    )

    st.markdown(
        f"""
1. **Review peak-hour services:** Examine bus schedules
   around {peak_hour}:00, when estimated passenger
   demand is highest in the selected period.

2. **Study busy routes:** Use scheduled route activity
   to identify routes that may need further review.

3. **Monitor busy stops:** Examine the busiest scheduled
   stops to identify areas that deserve service-planning attention.

4. **Validate delay estimates:** Compare simulated delay
   patterns with real-time GPS or arrival observations
   before making operational decisions.
"""
    )

st.divider()


# ==========================================
# 15. DETAILED DATA TABLES
# ==========================================

st.subheader("📋 Detailed Analysis Data")

with st.expander("View Hourly Analysis Data"):

    st.dataframe(
        demand_filtered[
            [
                "hour",
                "simulated_passengers",
                "scheduled_stop_visits"
            ]
        ],
        use_container_width=True,
        hide_index=True
    )

with st.expander("View Route Analysis Data"):

    st.dataframe(
        routes_filtered,
        use_container_width=True,
        hide_index=True
    )

with st.expander("View Bus Stop Data"):

    st.dataframe(
        stops,
        use_container_width=True,
        hide_index=True
    )


# ==========================================
# 16. DATA LIMITATIONS
# ==========================================

st.divider()

st.subheader("⚠️ Data Limitations")

st.warning(
    "GTFS provides scheduled transport information. "
    "Passenger counts and delay values are simulated "
    "for this project. They do not represent actual "
    "MTC passenger counts or GPS-based arrival delay "
    "observations."
)


# ==========================================
# 17. FOOTER
# ==========================================

st.success("Dashboard loaded successfully!")

st.caption(
    "Chennai Public Transport Demand & Delay Analysis | "
    "Python | Pandas | Streamlit | Plotly"
)
