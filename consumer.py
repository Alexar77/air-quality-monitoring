import uuid

from paho.mqtt import client as mqtt_client

from settings import BROKER, PORT, TOPIC, required


def handle_message(client, userdata, msg):
    text = msg.payload.decode(errors="replace")
    print(f"Received `{text}` from `{msg.topic}` topic", flush=True)


def connect_mqtt(on_message):
    client = mqtt_client.Client(
        mqtt_client.CallbackAPIVersion.VERSION2, f"subscribe-{uuid.uuid4().hex[:8]}"
    )
    client.username_pw_set(required("RABBITMQ_USERNAME"), required("RABBITMQ_PASSWORD"))

    def on_connect(client, userdata, flags, reason_code, properties):
        if reason_code == 0:
            print("Connected to MQTT Broker!", flush=True)
            # Subscribe here, so the subscription comes back after a reconnection.
            client.subscribe(TOPIC, qos=1)
        else:
            print(f"Failed to connect: {reason_code}", flush=True)

    client.on_connect = on_connect
    client.on_message = on_message
    client.connect(BROKER, PORT)
    return client


def run():
    client = connect_mqtt(handle_message)
    client.loop_forever()


if __name__ == "__main__":
    run()
