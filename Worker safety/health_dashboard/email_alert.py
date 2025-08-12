import smtplib
import logging
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s | %(levelname)s | %(message)s')

# Email Configuration
SENDER_EMAIL = "ivinethomas@karunya.edu.in"
APP_PASSWORD = "nugf vsed vwnq qsmk"
SUPERVISOR_EMAIL = "thomasivine6@gmail.com"  # Replace with your supervisor's email

def send_worker_email_alert(worker_name, risk_level, vitals, location, supervisor_email=SUPERVISOR_EMAIL):
    """Send an alert email when a worker's health is flagged as high risk."""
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
    msg['From'] = SENDER_EMAIL
    msg['To'] = supervisor_email
    msg['Subject'] = subject
    msg.attach(MIMEText(body, 'html'))

    try:
        with smtplib.SMTP_SSL('smtp.gmail.com', 465) as server:
            server.login(SENDER_EMAIL, APP_PASSWORD)
            server.sendmail(SENDER_EMAIL, supervisor_email, msg.as_string())
        logging.info(f"📧 Email successfully sent to {supervisor_email} for {worker_name}")
    except smtplib.SMTPAuthenticationError:
        logging.error("Authentication failed. Check your email address or app password.")
    except smtplib.SMTPConnectError:
        logging.error("Unable to connect to the SMTP server.")
    except Exception as e:
        logging.error(f"Failed to send email to {supervisor_email}: {e}")

def check_and_send_alerts(WORKERS, WORKER_INFO, worker_data, predict_risk):
    """
    Loop through all workers and send an alert if their latest vitals indicate HIGH risk.
    """
    for worker_name in WORKERS:
        data_list = worker_data.get(worker_name, [])
        if not data_list:
            continue  # Skip if no data for the worker

        last_vitals = data_list[-1]
        worker_location = f"{WORKER_INFO[worker_name]['zone']} ({WORKER_INFO[worker_name]['lat']}, {WORKER_INFO[worker_name]['lon']})"
        predicted_risk = predict_risk(last_vitals)

        if predicted_risk == "High":
            send_worker_email_alert(
                worker_name=worker_name,
                risk_level=predicted_risk,
                vitals=last_vitals,
                location=worker_location
            )
