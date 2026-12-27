import random
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from paho.mqtt import client as mqtt_client

# MQTT Broker Details
broker = 'BROKER_HOST'
port = 1883
topic = "/"
client_id = f'subscribe-{random.randint(0, 100)}'
username = 'MQTT_USERNAME'
password = 'MQTT_PASSWORD'

# Email Configuration
SMTP_SERVER = "smtp.gmail.com"  # Change for other providers
SMTP_PORT = 587
EMAIL_USER = "SENDER_EMAIL"
EMAIL_PASS = "EMAIL_APP_PASSWORD"
RECEIVER_EMAIL = "RECEIVER_EMAIL"


def send_email(value):
    subject = "MQTT Alert: High Value Detected!"
    message = f"Received high value: {value} from MQTT topic `{topic}`"

    msg = MIMEMultipart()
    msg['From'] = EMAIL_USER
    msg['To'] = RECEIVER_EMAIL
    msg['Subject'] = subject
    msg.attach(MIMEText(message, 'plain'))

    try:
        server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
        server.starttls()
        server.login(EMAIL_USER, EMAIL_PASS)
        server.sendmail(EMAIL_USER, RECEIVER_EMAIL, msg.as_string())
        server.quit()
        print("Email sent successfully")
    except Exception as e:
        print(f"Failed to send email: {e}")


def connect_mqtt() -> mqtt_client:
    def on_connect(client, userdata, flags, rc):
        if rc == 0:
            print("Connected to MQTT Broker!")
        else:
            print(f"Failed to connect, return code {rc}")

    client = mqtt_client.Client(mqtt_client.CallbackAPIVersion.VERSION1, client_id)
    client.username_pw_set(username, password)
    client.on_connect = on_connect
    client.connect(broker, port)
    return client


def subscribe(client: mqtt_client):
    def on_message(client, userdata, msg):
        try:
            value = int(msg.payload.decode())  # Convert message to integer
            print(f"Received `{value}` from `{msg.topic}` topic")

            if value > 4:  # Send email if value > 4
                send_email(value)
        except ValueError:
            print(f"Received non-numeric message: {msg.payload.decode()}")

    client.subscribe(topic)
    client.on_message = on_message


def run():
    client = connect_mqtt()
    subscribe(client)
    client.loop_forever()


if __name__ == '__main__':
    run()

