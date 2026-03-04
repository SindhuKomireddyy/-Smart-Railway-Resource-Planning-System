import streamlit as st
import pandas as pd
import joblib
import plotly.express as px
import plotly.graph_objects as go
from utils import coach_recommendation, demand_level, platform_congestion

st.set_page_config(page_title="Smart Railway Planner", layout="wide")

# -----------------------------
# CUSTOM UI STYLING
# -----------------------------
st.markdown("""
<style>

.main {
background: linear-gradient(120deg,#1f2937,#111827);
color:white;
}

[data-testid="stMetricValue"] {
font-size:28px;
font-weight:bold;
}

[data-testid="stMetricLabel"] {
font-size:14px;
}

.block-container {
padding-top: 2rem;
padding-bottom: 2rem;
}

div[data-testid="stMetric"] {
background: rgba(255,255,255,0.08);
padding: 20px;
border-radius: 15px;
backdrop-filter: blur(10px);
box-shadow: 0 8px 20px rgba(0,0,0,0.3);
transition: transform 0.2s;
}

div[data-testid="stMetric"]:hover {
transform: scale(1.03);
}

h1 {
color:#60a5fa;
}

h2,h3 {
color:#93c5fd;
}

</style>
""", unsafe_allow_html=True)

# -----------------------------
# SIDEBAR BRANDING
# -----------------------------
st.sidebar.title("🚆 Railway Planner")
st.sidebar.caption("AI Powered Railway Resource Planning System")

# -----------------------------
# LOAD DATA
# -----------------------------
df = pd.read_csv("railway.csv")
model = joblib.load("model/demand_model.pkl")

df["Date"] = pd.to_datetime(df["Date"])
df["Hour"] = df["Time"].str.split(":").str[0].astype(int)

# -----------------------------
# HEADER
# -----------------------------
st.title("🚆 Smart Railway Resource Planning System")
st.markdown("### AI-Powered Railway Resource Planning Dashboard")

# -----------------------------
# KPI DASHBOARD
# -----------------------------
with st.container():

    st.subheader("📊 Railway System Overview")

    total_trains = df["Train_ID"].nunique()
    avg_passengers = int(df["Passenger_Count"].mean())
    avg_delay = round(df["Delay_Minutes"].mean(), 2)
    busiest_route = df.groupby("Route")["Passenger_Count"].mean().idxmax()

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("🚆 Total Trains", total_trains)
    col2.metric("👥 Avg Passengers", avg_passengers)
    col3.metric("⏱ Avg Delay (mins)", avg_delay)
    col4.metric("🔥 Busiest Route", busiest_route)

st.divider()

# -----------------------------
# SIDEBAR INPUT
# -----------------------------
st.sidebar.header("Train Planning Inputs")

source = st.sidebar.selectbox("Source", df["Source"].unique())
destination = st.sidebar.selectbox("Destination", df["Destination"].unique())

month = st.sidebar.slider("Month", 1, 12, 6)
day = st.sidebar.slider("Day", 1, 31, 15)
hour = st.sidebar.slider("Hour", 0, 23, 18)

holiday = st.sidebar.selectbox("Holiday Indicator", [0, 1])
weekend = st.sidebar.selectbox("Weekend Indicator", [0, 1])

coaches = st.sidebar.slider("Number of Coaches", 10, 24, 16)

source_code = df["Source"].astype("category").cat.codes[df["Source"] == source].iloc[0]
dest_code = df["Destination"].astype("category").cat.codes[df["Destination"] == destination].iloc[0]

prediction = None

# -----------------------------
# DEMAND PREDICTION
# -----------------------------
if st.sidebar.button("Predict Passenger Demand"):

    features = [[
        source_code,
        dest_code,
        month,
        day,
        hour,
        holiday,
        weekend,
        coaches
    ]]

    with st.spinner("Predicting passenger demand..."):

        prediction = int(model.predict(features)[0])

        st.subheader("📈 Prediction Result")

        col1, col2, col3 = st.columns(3)

        col1.metric("Predicted Passengers", prediction)
        col2.metric("Demand Level", demand_level(prediction))
        col3.metric("Coach Recommendation", coach_recommendation(prediction, coaches))

# -----------------------------
# COACH SIMULATOR
# -----------------------------
st.subheader("🚆 Coach Allocation Simulator")

seats_per_coach = 72
capacity = coaches * seats_per_coach

st.write("Seat Capacity:", capacity)

if prediction:

    if prediction > capacity:
        st.error("⚠ Overcrowding Risk! Add more coaches.")
    else:
        st.success("✅ Seats are sufficient.")

st.divider()

# -----------------------------
# DEMAND CHARTS
# -----------------------------
col1, col2 = st.columns(2)

with col1:

    st.subheader("📊 Demand by Route")

    route_demand = df.groupby("Route")["Passenger_Count"].mean().reset_index()

    fig = px.bar(route_demand, x="Route", y="Passenger_Count", color="Passenger_Count")

    st.plotly_chart(fig, use_container_width=True)

with col2:

    st.subheader("⏰ Demand by Hour")

    time_demand = df.groupby("Hour")["Passenger_Count"].mean().reset_index()

    fig2 = px.line(time_demand, x="Hour", y="Passenger_Count", markers=True)

    st.plotly_chart(fig2, use_container_width=True)

st.divider()

# -----------------------------
# PLATFORM CONGESTION
# -----------------------------
st.subheader("🚉 Platform Congestion Risk")

congestion = platform_congestion(df)

st.dataframe(congestion)

st.divider()

# -----------------------------
# PEAK TRAVEL ALERTS
# -----------------------------
st.subheader("🚨 Peak Travel Alerts")

avg_demand = df["Passenger_Count"].mean()

peak_routes = df[df["Passenger_Count"] > avg_demand * 1.3]

st.dataframe(peak_routes[["Route", "Date", "Time", "Passenger_Count"]].head(10))

st.divider()

# -----------------------------
# DEMAND HEATMAP
# -----------------------------
st.subheader("🔥 Demand Heatmap")

heatmap_data = df.groupby(["Route", "Hour"])["Passenger_Count"].mean().reset_index()

heatmap = heatmap_data.pivot(index="Route", columns="Hour", values="Passenger_Count")

heatmap = heatmap.fillna(0)

fig3 = px.imshow(
    heatmap.values,
    labels=dict(x="Hour", y="Route", color="Demand"),
    x=heatmap.columns,
    y=heatmap.index,
    aspect="auto"
)

st.plotly_chart(fig3, use_container_width=True)

st.divider()

# -----------------------------
# ROUTE MAP
# -----------------------------
st.subheader("🗺 Railway Route Map")

city_coords = {
    "Hyderabad": (17.3850, 78.4867),
    "Vijayawada": (16.5062, 80.6480),
    "Bangalore": (12.9716, 77.5946),
    "Chennai": (13.0827, 80.2707),
    "Delhi": (28.7041, 77.1025),
    "Mumbai": (19.0760, 72.8777),
    "Visakhapatnam": (17.6868, 83.2185),
    "Secunderabad": (17.4399, 78.4983),
    "Tirupati": (13.6288, 79.4192),
    "Howrah": (22.5958, 88.2636)
}

routes = df[["Source", "Destination"]].drop_duplicates()

fig_map = go.Figure()

for _, row in routes.iterrows():

    src = row["Source"]
    dst = row["Destination"]

    if src in city_coords and dst in city_coords:

        lat1, lon1 = city_coords[src]
        lat2, lon2 = city_coords[dst]

        fig_map.add_trace(go.Scattergeo(
            lon=[lon1, lon2],
            lat=[lat1, lat2],
            mode="lines",
            line=dict(width=2),
        ))

fig_map.update_layout(
    geo=dict(scope="asia", projection_type="natural earth"),
    title="Railway Routes"
)

st.plotly_chart(fig_map, use_container_width=True)

st.divider()

# -----------------------------
# SIMPLE CHATBOT
# -----------------------------
st.markdown("### 🤖 Railway AI Assistant")

question = st.text_input("Ask about railway demand:")

if question:

    q = question.lower()

    if "busiest route" in q:
        route = df.groupby("Route")["Passenger_Count"].mean().idxmax()
        st.success(f"The busiest route is {route}")

    elif "peak hour" in q:
        peak_hour = df.groupby("Hour")["Passenger_Count"].mean().idxmax()
        st.success(f"Peak travel hour is {peak_hour}:00")

    elif "delay" in q:
        avg_delay = df["Delay_Minutes"].mean()
        st.success(f"Average delay is {avg_delay:.2f} minutes")

    elif "platform" in q:
        platform = df["Platform_Number"].value_counts().idxmax()
        st.success(f"Platform {platform} is the busiest")

    elif "passenger" in q:
        avg = int(df["Passenger_Count"].mean())
        st.success(f"Average passenger demand is {avg}")

    else:
        st.info("Try asking: busiest route, peak hour, platform congestion")

st.divider()

# -----------------------------
# FOOTER
# -----------------------------
st.caption("Smart Railway Resource Planning System | Built with Streamlit & Machine Learning")