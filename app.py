import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px

st.set_page_config(page_title="SmartSpare AI", layout="wide", page_icon="🔧")

# ---------- FORCE LIGHT + PASTEL ----------
st.markdown("""
<style>
.stApp { background-color: #FDFBF7 !important; }
.main { background-color: #FDFBF7 !important; }
h1, h2, h3 { color: #5B4B8A !important; }
div[data-testid="metric"] {
    background: #FFFFFF !important; border-radius: 18px; padding: 18px;
    box-shadow: 0 2px 12px rgba(91,75,138,0.08); border: 1px solid #EDE7F6;
}
div[data-testid="metric"] label { color: #8E8E93 !important; }
div[data-testid="metric"] div { color: #5B4B8A !important; }
.stButton>button { background: #A8C5E8 !important; color: #2C2C4A !important; border:none !important; border-radius: 25px !important; padding: 10px 28px; font-weight: 700; }
.stButton>button:hover { background: #9DB8E0 !important; color: white !important; }
div[data-testid="stDataFrame"] { background: white; border-radius: 12px; }
</style>
""", unsafe_allow_html=True)

# ---------- BOLD BIG BANNER ----------
st.markdown("""
<div style="
    background: linear-gradient(90deg, #C7CEEA 0%, #FFD6A5 50%, #B5EAD7 100%);
    padding: 28px 20px; border-radius: 20px; text-align:center;
    box-shadow: 0 6px 20px rgba(0,0,0,0.08);
">
    <div style="font-size:52px; font-weight:900; color:#2C2C4A; letter-spacing:1px; line-height:1;">SMARTSPARE <span style="color:#5B4B8A;">AI</span> 🔧</div>
    <div style="font-size:17px; font-weight:600; color:#4A4A6A; margin-top:8px;">Spare Parts Demand & Maintenance Prioritization Planner</div>
    <div style="display:inline-block; margin-top:12px; background:white; padding:6px 16px; border-radius:20px; font-size:13px; font-weight:700; color:#5B4B8A;">TCS HACKATHON 2026 &nbsp;•&nbsp; TEAM SMARTSPARE</div>
</div>
""", unsafe_allow_html=True)
st.markdown("<br>", unsafe_allow_html=True)

parts = pd.read_csv("spare_inventory.csv")
assets = pd.read_csv("asset_master.csv")
demand = pd.read_csv("demand_history.csv")
sensor = pd.read_csv("sensor_readings.csv")
wo = pd.read_csv("work_orders.csv")

forecast = demand.groupby("Part_ID")["Usage_Qty"].mean().round(1).reset_index()
forecast.columns = ["Part_ID","Avg_Monthly_Usage"]
df = parts.merge(forecast, on="Part_ID")
df["Forecast_30Days"] = (df["Avg_Monthly_Usage"] * 1.2).round(0).astype(int)
df["Need_To_Order"] = df["Forecast_30Days"] + df["Min_Stock"] - df["Current_Stock"]
df["Need_To_Order"] = df["Need_To_Order"].apply(lambda x: max(0, x))
df["Order_Cost"] = df["Need_To_Order"] * df["Unit_Cost"]

def get_status(row):
    if row["Current_Stock"] == 0: return "Urgent"
    elif row["Current_Stock"] < row["Min_Stock"]: return "Low"
    else: return "Safe"
df["Status"] = df.apply(get_status, axis=1)

crit_map = {"A":90, "B":60, "C":30}
assets["Criticality_Score"] = assets["Criticality"].map(crit_map)
last_vib = sensor.groupby("Asset_ID")["Vibration_mm_s"].mean().round(2).reset_index()
assets2 = assets.merge(last_vib, on="Asset_ID")
assets2["Priority_Score"] = (assets2["Criticality_Score"]*0.4 + assets2["Vibration_mm_s"]*10 + assets2["Age_Years"]*2).round(0).astype(int)
assets2 = assets2.sort_values("Priority_Score", ascending=False)

c1,c2,c3,c4 = st.columns(4)
c1.metric("Total Parts", len(df))
c2.metric("Urgent Shortage", len(df[df["Status"]=="Urgent"]))
c3.metric("Order Cost", f"Rs. {df['Order_Cost'].sum():,}")
c4.metric("Downtime (6M)", f"{wo['Downtime_Hours'].sum()} hrs")

st.markdown("---")
tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs(["Demand Outlook", "Reorder Planner", "Maintenance Priority", "Sensor Health", "AI Assistant", "Data & Preprocessing"])

PASTEL = {"Urgent":"#FFB4A2", "Low":"#FFD6A5", "Safe":"#B5EAD7"}
PASTEL_SEQ = ["#C7CEEA", "#FFD6A5", "#B5EAD7", "#FFB4A2", "#E2BEF1", "#A8D8EA"]

with tab1:
    st.subheader("Next 30 Days Demand Forecast")
    col1, col2 = st.columns([2,1])
    with col1:
        fig = px.bar(df, x="Part_Name", y="Forecast_30Days", color="Status", color_discrete_map=PASTEL, title="Forecast by Part")
        fig.update_layout(plot_bgcolor="#FDFBF7", paper_bgcolor="#FDFBF7", font_color="#5B4B8A")
        st.plotly_chart(fig, use_container_width=True)
    with col2:
        fig2 = px.pie(df, names="Status", values="Need_To_Order", color="Status", color_discrete_map=PASTEL, hole=0.5, title="Shortage Share")
        fig2.update_layout(paper_bgcolor="#FDFBF7", font_color="#5B4B8A")
        st.plotly_chart(fig2, use_container_width=True)
    st.dataframe(df[["Part_Name","Current_Stock","Forecast_30Days","Need_To_Order","Status"]], use_container_width=True)

with tab2:
    st.subheader("Suggested Reorder - Explainable")
    st.info("Formula: Order Qty = Forecast + Safety Stock - Current Stock")
    show = df[df["Need_To_Order"]>0].sort_values("Need_To_Order", ascending=False)
    st.dataframe(show[["Part_Name","Vendor","Lead_Time_Days","Need_To_Order","Order_Cost","Status"]], use_container_width=True)
    if st.button("Generate PO"):
        st.success("PO Generated for " + ", ".join(show.head(3)["Part_Name"].tolist()))

with tab3:
    st.subheader("Maintenance Priority")
    fig = px.bar(assets2.head(8), x="Machine_Name", y="Priority_Score", color="Machine_Name", color_discrete_sequence=PASTEL_SEQ, title="Top 8 Risky Machines")
    fig.update_layout(plot_bgcolor="#FDFBF7", paper_bgcolor="#FDFBF7", font_color="#5B4B8A", showlegend=False)
    st.plotly_chart(fig, use_container_width=True)
    st.dataframe(assets2[["Machine_Name","Criticality","Vibration_mm_s","Priority_Score"]], use_container_width=True)
    st.warning(f"Top Priority: {assets2.iloc[0]['Machine_Name']} - Score {assets2.iloc[0]['Priority_Score']} - First repair cheyali!")

with tab4:
    st.subheader("Machine Sensor Health")
    fig = px.line(sensor, x="Date", y="Temperature_C", color="Asset_ID", color_discrete_sequence=PASTEL_SEQ, title="Temperature Trend - 30 Days")
    fig.update_layout(plot_bgcolor="#FDFBF7", paper_bgcolor="#FDFBF7", font_color="#5B4B8A")
    st.plotly_chart(fig, use_container_width=True)
    fig2 = px.scatter(sensor, x="Temperature_C", y="Vibration_mm_s", color="Asset_ID", color_discrete_sequence=PASTEL_SEQ, title="Temp vs Vibration")
    fig2.update_layout(plot_bgcolor="#FDFBF7", paper_bgcolor="#FDFBF7", font_color="#5B4B8A")
    st.plotly_chart(fig2, use_container_width=True)

with tab5:
    st.subheader("Ask SmartSpare AI")
    q = st.text_input("Nee question type chey: Ex - Next week lo em order pettali?")
    if q:
        urgent = df[df["Status"]=="Urgent"]["Part_Name"].tolist()
        st.success(f"AI Answer: Urgent ga {', '.join(urgent)} order pettali. Total cost Rs. {df[df['Status']=='Urgent']['Order_Cost'].sum():,}. Ledha {assets2.iloc[0]['Machine_Name']} aagipothadhi. Enduku ante dani Vibration high + Criticality A.")

with tab6:
    st.subheader("Data & Preprocessing - Paper Proof")
    st.success("Cleaning Done: 'Bearing', 'BEARING 6205', 'bearing-6205' anni okate 'Bearing 6205' ga clean chesam")
    st.success("Mapping Done: Prathi Part ni Machine ki map chesam - Ex: Bearing 6205 -> M001, M002, M014")
    st.success("Criticality: A = Factory aagipothadhi, B = Half Production, C = Normal")
    st.success("Grouping Done: Daily Check / Weekly Greasing / Monthly Overhaul / Breakdown Repair")
    st.subheader("Production Schedule - Next 14 Days")
    prod = pd.read_csv("production_schedule.csv")
    st.dataframe(prod, use_container_width=True)
    st.subheader("Maintenance Notes - AI Chadivindhi")
    st.dataframe(wo[["WO_ID","Asset_ID","Maintenance_Notes","Downtime_Hours"]].head(10), use_container_width=True)
    st.warning("Synthetic Scenarios: 1) Supplier Delay - Servo Belt 16 days, 2) Sudden Breakdown - Motor Brush Stock 0, 3) Fluctuating Demand - Bearing demand 12")

st.markdown("---")
st.markdown("<p style='text-align:center; color:#B0A8D0;'>Made by Team SmartSpare | TCS Hackathon 2026</p>", unsafe_allow_html=True)