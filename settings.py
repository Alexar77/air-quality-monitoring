"""Connection settings. Everything private comes from environment variables or a .env file."""

import os
import sys
from pathlib import Path


def load_env_file(path):
    """Read KEY=value lines. Variables that are already set win."""
    if not path.exists():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            key, value = line.split("=", 1)
            os.environ.setdefault(key.strip(), value.strip())


def required(name):
    value = os.environ.get(name)
    if not value:
        sys.exit(f"{name} is not set. Copy .env.example to .env and fill it in.")
    return value


load_env_file(Path(__file__).with_name(".env"))

BROKER = os.environ.get("MQTT_HOST", "localhost")
PORT = int(os.environ.get("MQTT_PORT", "1883"))
TOPIC = os.environ.get("MQTT_TOPIC", "/")
ALERT_ABOVE = float(os.environ.get("ALERT_ABOVE", "4"))
