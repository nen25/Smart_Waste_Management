import streamlit as st
import pandas as pd
import random
import time
from datetime import datetime

st.set_page_config(
    page_title="Smart Waste Management System",
    page_icon="🗑️",
    layout="wide"
)

st.title("🗑️ Smart Waste Management System")
st.caption("Company-Level | IoT • AI • Big Data • Smart City Application")

st.sidebar.header("⚙️ System Controls")

auto_refresh = st.sidebar.checkbox("🔄 Auto Refresh (every 5 seconds)")
bin_count = st.sidebar.slider("Number of Smart Bins", 10, 100, 50)

if auto_refresh:
    time.sleep(5)
    st.rerun()


@st.cache_data
def generate_bin_data(n):
    locations = [
        "Library", "Canteen", "Hostel", "Admin Block",
        "Parking Area", "Laboratory", "Shopping Complex"
    ]
    data = []

    for i in range(1, n + 1):
        waste = random.randint(5, 100)
        humidity = random.randint(30, 90)
        gas = random.randint(200, 1200)

        data.append({
            "Bin ID": f"BIN-{i:03}",
            "Location": random.choice(locations),
            "Waste Level (%)": waste,
            "Temperature (°C)": random.randint(20, 60),
            "Humidity (%)": humidity,
            "Gas Level (ppm)": gas,
            "Last Updated": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        })

    return pd.DataFrame(data)

df = generate_bin_data(bin_count)


def bin_status(level):
    if level < 40:
        return "🟢 Empty"
    elif level < 75:
        return "🟡 Medium"
    else:
        return "🔴 Full"

def priority(level):
    if level >= 75:
        return "High"
    elif level >= 40:
        return "Medium"
    else:
        return "Low"

def health_risk(row):
    if row["Gas Level (ppm)"] > 800 or row["Waste Level (%)"] > 85:
        return "🔴 High Risk"
    elif row["Waste Level (%)"] > 60:
        return "🟠 Medium Risk"
    else:
        return "🟢 Low Risk"

df["Status"] = df["Waste Level (%)"].apply(bin_status)
df["Priority Level"] = df["Waste Level (%)"].apply(priority)
df["Health Risk"] = df.apply(health_risk, axis=1)


df["Predicted Full Time (hrs)"] = (
    (100 - df["Waste Level (%)"]) /
    (df["Humidity (%)"] / 20 + 1)
).round(2)


df["Collection Cost (₹)"] = df["Waste Level (%)"].apply(
    lambda x: 500 if x >= 75 else 250 if x >= 40 else 100
)


st.sidebar.header("🔍 Filters")

location_filter = st.sidebar.multiselect(
    "Select Location",
    sorted(df["Location"].unique())
)

risk_filter = st.sidebar.multiselect(
    "Select Health Risk",
    df["Health Risk"].unique()
)

if location_filter:
    df = df[df["Location"].isin(location_filter)]

if risk_filter:
    df = df[df["Health Risk"].isin(risk_filter)]


st.subheader("📌 Key Performance Indicators")

kpi1, kpi2, kpi3, kpi4 = st.columns(4)

kpi1.metric("Total Bins", len(df))
kpi2.metric("Critical Bins", len(df[df["Health Risk"] == "🔴 High Risk"]))
kpi3.metric("Average Fill (%)", round(df["Waste Level (%)"].mean(), 2))
kpi4.metric("Estimated Cost (₹)", df["Collection Cost (₹)"].sum())


st.subheader("📊 Real-Time Smart Bin Monitoring")
st.dataframe(df, use_container_width=True)

v1, v2 = st.columns(2)

with v1:
    st.subheader("📈 Waste Level Distribution")
    st.bar_chart(df.set_index("Bin ID")["Waste Level (%)"])

with v2:
    st.subheader("🔥 Gas Level Monitoring")
    st.line_chart(df.set_index("Bin ID")["Gas Level (ppm)"])


st.subheader("🚨 Smart Alerts & Notifications")

critical_bins = df[df["Health Risk"] == "🔴 High Risk"]

if not critical_bins.empty:
    for _, row in critical_bins.iterrows():
        st.error(
            f"⚠️ {row['Bin ID']} at {row['Location']} "
            f"has HIGH RISK (Gas: {row['Gas Level (ppm)']} ppm)"
        )
else:
    st.success("✅ No critical alerts detected")

st.subheader("🚛 Optimized Waste Collection Route")

route_df = df[
    (df["Priority Level"] == "High") |
    (df["Health Risk"] == "🔴 High Risk")
].sort_values(
    by=["Waste Level (%)", "Gas Level (ppm)"],
    ascending=False
)[["Bin ID", "Location", "Priority Level", "Health Risk"]]

st.table(route_df)


st.subheader("⬇ Data Export")

st.download_button(
    "Download Smart Waste Data (CSV)",
    df.to_csv(index=False),
    file_name="smart_waste_data.csv",
    mime="text/csv"
)

st.markdown("---")
st.caption(
    "Final Year Project | Smart Waste Management System | "
    "IoT Sensors • AI Prediction • Big Data Analytics • Smart City"
)
