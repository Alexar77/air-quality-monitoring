# Air quality monitoring: messages and alerts

The messaging part of a university project about air quality. A producer sends values to a RabbitMQ broker over MQTT, one consumer prints them, and a second consumer sends an email when a value is too high.

Made by a team of two at Harokopio University of Athens.

> **What is here and what is not.** The full project also collected measurements from [OpenAQ](https://openaq.org) for Athens and Thessaloniki, calculated the US EPA air quality index, and showed the stations on a map with user accounts. That code is not in this repository. The producer here sends the test values 1 to 5.

## How it works

```mermaid
flowchart LR
    P[producer.py] -- MQTT --> R[(RabbitMQ)]
    R -- MQTT --> C1[consumer.py<br>prints every value]
    R -- MQTT --> C2[consumer2.py<br>checks the limit]
    C2 -- value above 4 --> E[Email alert]
```

## Built with

Python, [paho-mqtt](https://pypi.org/project/paho-mqtt/), RabbitMQ with its MQTT plugin, Docker Compose.

## How to run

1. Copy the settings file and fill it in. Choose any user name and password for the broker.

   ```bash
   cp .env.example .env
   ```

2. Start the broker and install the Python package:

   ```bash
   docker compose up -d
   pip install -r requirements.txt
   ```

3. Start a consumer in one terminal and the producer in another:

   ```bash
   python consumer.py
   ```

   ```bash
   python producer.py
   ```

`consumer2.py` also needs the email settings in `.env`. For Gmail, `EMAIL_PASS` is an app password, not the password of the account.

## Changes since the coursework version

- The server address, the logins and the email password were written in the code. They now come from a `.env` file that is never committed.
- The producer crashed inside its network thread on every connection, and it said "Send" even when the broker had refused the login. It now waits for the broker's answer and reports a refused login.
- After a lost connection the consumers reconnected but received nothing. They now subscribe again.
- Decimal values such as `4.5` were treated as "non-numeric" and never caused an alert.
- Two consumers could get the same client name and disconnect each other.
- The Docker setup opened the MQTT port but did not turn on RabbitMQ's MQTT plugin. The ports are also open only to your own computer by default.

## Tested

- 10 automatic tests: `pip install pytest`, then `python -m pytest`.
- The producer and both consumers were run together against a real RabbitMQ 3.13 broker, including a wrong password and a lost connection.
- Not tested: the Docker Compose file, and sending a real email (the alert was followed only up to a stand-in mail server).

## Authors

Alex Aratos and Giannis Tsitas.
