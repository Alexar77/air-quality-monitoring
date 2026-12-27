import time
import uuid

from paho.mqtt import client as mqtt_client

from settings import BROKER, PORT, TOPIC, required


def connect_mqtt():
    client = mqtt_client.Client(
        mqtt_client.CallbackAPIVersion.VERSION2, f"publish-{uuid.uuid4().hex[:8]}"
    )
    client.username_pw_set(required("RABBITMQ_USERNAME"), required("RABBITMQ_PASSWORD"))
    refused = []

    def on_connect(client, userdata, flags, reason_code, properties):
        if reason_code == 0:
            print("Connected to MQTT Broker!")
        else:
            refused.append(reason_code)

    client.on_connect = on_connect
    client.connect(BROKER, PORT)
    client.loop_start()

    # Wait for the broker's answer: a wrong password is only known at this point.
    deadline = time.time() + 10
    while not client.is_connected() and not refused and time.time() < deadline:
        time.sleep(0.05)
    if not client.is_connected():
        client.loop_stop()
        raise ConnectionError(f"The broker did not accept the connection: {refused or 'no answer'}")
    return client


def publish(client, delay=1):
    for msg_count in range(1, 6):
        time.sleep(delay)
        result = client.publish(TOPIC, str(msg_count), qos=1)
        result.wait_for_publish(timeout=10)
        if result.is_published():
            print(f"Sent `{msg_count}` to topic `{TOPIC}`")
        else:
            print(f"Failed to send message to topic {TOPIC}")


def run():
    client = connect_mqtt()
    try:
        publish(client)
    finally:
        client.disconnect()
        client.loop_stop()


if __name__ == "__main__":
    run()
