import os
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

from consumer import connect_mqtt
from settings import ALERT_ABOVE, TOPIC, required

SMTP_SERVER = os.environ.get("SMTP_SERVER", "smtp.gmail.com")
SMTP_PORT = int(os.environ.get("SMTP_PORT", "587"))


def send_email(value):
    sender = required("EMAIL_USER")
    receiver = required("RECEIVER_EMAIL")

    msg = MIMEMultipart()
    msg["From"] = sender
    msg["To"] = receiver
    msg["Subject"] = "MQTT Alert: High Value Detected!"
    msg.attach(MIMEText(f"Received high value: {value} from MQTT topic `{TOPIC}`", "plain"))

    try:
        with smtplib.SMTP(SMTP_SERVER, SMTP_PORT, timeout=20) as server:
            server.starttls()
            server.login(sender, required("EMAIL_PASS"))
            server.sendmail(sender, receiver, msg.as_string())
        print("Email sent successfully", flush=True)
    except (OSError, smtplib.SMTPException) as e:
        print(f"Failed to send email: {e}", flush=True)


def handle_message(client, userdata, msg):
    text = msg.payload.decode(errors="replace")
    try:
        value = float(text)
    except ValueError:
        print(f"Received non-numeric message: {text}", flush=True)
        return

    print(f"Received `{text}` from `{msg.topic}` topic", flush=True)
    if value > ALERT_ABOVE:
        send_email(text)


def run():
    # Stop now if the email settings are missing, not when the first alert comes.
    for name in ("EMAIL_USER", "EMAIL_PASS", "RECEIVER_EMAIL"):
        required(name)
    client = connect_mqtt(handle_message)
    client.loop_forever()


if __name__ == "__main__":
    run()
