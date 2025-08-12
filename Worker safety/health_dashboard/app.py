import streamlit as st
import asyncio
import os
import pandas as pd
from datetime import datetime
import pydeck as pdk
from simulator import get_simulated_vitals
from risk_model import predict_risk
from streamlit_autorefresh import st_autorefresh
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

# Initialize asyncio event loop
try:
    asyncio.get_running_loop()
except RuntimeError:
    asyncio.set_event_loop(asyncio.new_event_loop())

# Email Sending Function
def send_worker_email_alert(worker_name, risk_level, vitals, location, supervisor_email="thomasivine6@gmail.com"):
    sender_email = "ivinethomas@karunya.edu.in"
    password = "nugf vsed vwnq qsmk"

    subject = f"🚨 [ALERT] {worker_name} - {risk_level} Risk Detected!"
    body = f"""
    <html>
        <body style="font-family: Arial, sans-serif;">
            <h2>🚧 Worker Safety Alert 🚧</h2>
            <p><strong>Worker:</strong> {worker_name}<br>
            <strong>Risk Level:</strong> {risk_level}</p>

            <h3>📊 Current Vitals:</h3>
            <ul>
                <li>Heart Rate: {vitals['heart_rate']} bpm</li>
                <li>Temperature: {vitals['temperature']} °C</li>
                <li>Oxygen Saturation: {vitals['oxygen_saturation']} %</li>
                <li>Respiratory Rate: {vitals['respiratory_rate']} breaths/min</li>
            </ul>

            <p><strong>📍 Last Known Location:</strong> {location}</p>
            <p><strong>⏰ Alert Time:</strong> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>

            <p style="color:red;"><strong>Please take immediate action if necessary.</strong></p>
            <hr>
            <p>Regards,<br>Worker Health Monitoring System</p>
        </body>
    </html>
    """
    msg = MIMEMultipart("alternative")
    msg['From'] = sender_email
    msg['To'] = supervisor_email
    msg['Subject'] = subject
    msg.attach(MIMEText(body, 'html'))

    try:
        with smtplib.SMTP_SSL('smtp.gmail.com', 465) as server:
            server.login(sender_email, password)
            server.sendmail(sender_email, supervisor_email, msg.as_string())
        st.sidebar.success(f"📧 Email sent for {worker_name} ({risk_level})")
    except Exception as e:
        st.sidebar.error(f"Email sending failed: {e}")

# Worker Configuration
WORKER_INFO = {
    "Worker 1": {"photo": "43.jpg", "role": "Welder", "zone": "Zone A", "lat": 12.9716, "lon": 77.5946},
    "Worker 2": {"photo": "76.jpg", "role": "Electrician", "zone": "Zone B", "lat": 12.9721, "lon": 77.5951},
    "Worker 3": {"photo": "94.jpg", "role": "Technician", "zone": "Zone C", "lat": 12.9730, "lon": 77.5965}
}
WORKERS = list(WORKER_INFO.keys())
MAX_HISTORY = 20

st.set_page_config(page_title="Worker Health Dashboard", layout="wide")
st.title("🩺 Real-time Worker Health Monitoring Dashboard")
st.sidebar.header("🔧 Configuration Panel")
refresh_enabled = st.sidebar.toggle("🔄 Enable Auto-Refresh", value=True)
if refresh_enabled:
    st_autorefresh(interval=5000, key="refresh")

selected_worker = st.sidebar.selectbox("👷 Select Worker", WORKERS)
worker = WORKER_INFO[selected_worker]
if os.path.exists(worker["photo"]):
    st.sidebar.image(worker["photo"], caption=selected_worker, use_column_width=True)
else:
    st.sidebar.warning("⚠️ Worker photo not found.")

st.sidebar.markdown(f"**🛠 Role:** {worker['role']}")
st.sidebar.markdown(f"**📍 Zone:** {worker['zone']}")

st.sidebar.markdown("### 🚨 Alert Thresholds")
hr_threshold = st.sidebar.slider("Heart Rate (bpm)", 80, 150, 120)
temp_threshold = st.sidebar.slider("Temperature (°C)", 36.0, 40.0, 38.5)
oxy_threshold = st.sidebar.slider("Oxygen Saturation (%)", 85, 100, 93)
resp_threshold = st.sidebar.slider("Respiratory Rate", 10, 35, 25)

if "worker_data" not in st.session_state:
    st.session_state.worker_data = {worker: [] for worker in WORKERS}
if "worker_alerts" not in st.session_state:
    st.session_state.worker_alerts = {worker: [] for worker in WORKERS}
if "worker_risks" not in st.session_state:
    st.session_state.worker_risks = {worker: 0 for worker in WORKERS}

# Generate Vitals for Selected Worker
current_time = datetime.now().strftime("%H:%M:%S")
vitals = get_simulated_vitals()
vitals["time"] = current_time
st.session_state.worker_data[selected_worker].append(vitals)
st.session_state.worker_data[selected_worker] = st.session_state.worker_data[selected_worker][-MAX_HISTORY:]
df = pd.DataFrame(st.session_state.worker_data[selected_worker])
latest = df.iloc[-1]

risk = predict_risk(latest)
risk_map = {"Low": 0, "Moderate": 1, "High": 2}
st.session_state.worker_risks[selected_worker] = risk_map.get(risk, 0)

st.header(f"👨‍🏭 {selected_worker} - Current Health Overview")
st.subheader("📊 Vitals Snapshot")
metric_cols = st.columns(4)
metric_cols[0].metric("Heart Rate (bpm)", latest["heart_rate"])
metric_cols[1].metric("Temperature (°C)", latest["temperature"])
metric_cols[2].metric("Oxygen Saturation (%)", latest["oxygen_saturation"])
metric_cols[3].metric("Respiratory Rate", latest["respiratory_rate"])

st.subheader("🤖 Predicted Risk Level")
color_map = {"High": ("#ff4d4f", "🚨 HIGH RISK"), "Moderate": ("#ffc53d", "⚠️ MODERATE RISK"), "Low": ("#52c41a", "✅ LOW RISK")}
bg_color, label = color_map.get(risk, ("#d9d9d9", "Unknown"))
st.markdown(f'<div style="color:white;background-color:{bg_color};padding:10px;border-radius:8px;text-align:center;font-weight:bold">{label}</div>', unsafe_allow_html=True)

st.subheader("🧠 AI-Driven Recommendation")
if risk == "High":
    st.error("🔴 Immediate attention required. Recommend medical evaluation.")
elif risk == "Moderate":
    st.warning("🟠 Suggest short rest and hydration.")
else:
    st.success("🟢 All vitals normal. No action needed.")

st.subheader("📈 Vitals Trend Analysis")
trend_cols = st.columns(2)
with trend_cols[0]:
    st.line_chart(df.set_index("time")[["heart_rate", "respiratory_rate"]])
with trend_cols[1]:
    st.line_chart(df.set_index("time")[["temperature", "oxygen_saturation"]])

# Real-Time Alert and Email Logic for All Workers
for worker_name in WORKERS:
    data_list = st.session_state.worker_data.get(worker_name, [])
    if not data_list:
        continue

    last_vitals = data_list[-1]
    predicted_risk = predict_risk(last_vitals)
    worker_location = f"{WORKER_INFO[worker_name]['zone']} ({WORKER_INFO[worker_name]['lat']}, {WORKER_INFO[worker_name]['lon']})"

    # Trigger email if high risk
    if predicted_risk == "High":
        send_worker_email_alert(
            worker_name=worker_name,
            risk_level=predicted_risk,
            vitals=last_vitals,
            location=worker_location
        )

# Alert History
if st.checkbox("📜 Show Alert History"):
    alert_df = pd.DataFrame(st.session_state.worker_alerts[selected_worker])
    if not alert_df.empty:
        st.dataframe(alert_df)
    else:
        st.info("No alerts recorded so far.")

# Real-Time Map
st.subheader("📍 Real-Time Worker Location Map")
map_data = []
for name, info in WORKER_INFO.items():
    map_data.append({"name": name, "lat": info["lat"], "lon": info["lon"], "risk": st.session_state.worker_risks.get(name, 0)})

location_df = pd.DataFrame(map_data)
color_mapping = {0: [0, 255, 0], 1: [255, 165, 0], 2: [255, 0, 0]}
location_df["color"] = location_df["risk"].map(color_mapping)

st.pydeck_chart(pdk.Deck(
    map_style="mapbox://styles/mapbox/light-v9",
    initial_view_state=pdk.ViewState(latitude=12.9716, longitude=77.5946, zoom=14, pitch=45),
    layers=[pdk.Layer("ScatterplotLayer", data=location_df, get_position='[lon, lat]', get_fill_color='color', get_radius=100, pickable=True)],
    tooltip={"text": "{name} - Risk Level: {risk}"}
))
