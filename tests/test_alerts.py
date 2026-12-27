import importlib
import os
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


@pytest.fixture
def consumer2(monkeypatch):
    for name in ("RABBITMQ_USERNAME", "RABBITMQ_PASSWORD", "EMAIL_USER", "EMAIL_PASS", "RECEIVER_EMAIL"):
        monkeypatch.setenv(name, "test@example.com")
    return importlib.import_module("consumer2")


@pytest.mark.parametrize(
    "payload, alerts",
    [(b"4", 0), (b"5", 1), (b"4.5", 1), (b"-1", 0), (b"nan", 0), (b"hello", 0), (b"\xff\xfe", 0)],
)
def test_email_only_above_the_limit(consumer2, monkeypatch, payload, alerts):
    sent = []
    monkeypatch.setattr(consumer2, "send_email", sent.append)
    consumer2.handle_message(None, None, SimpleNamespace(payload=payload, topic="/"))
    assert len(sent) == alerts


def test_email_problem_does_not_stop_the_consumer(consumer2, monkeypatch, capsys):
    def broken(*args, **kwargs):
        raise OSError("no network")

    monkeypatch.setattr(consumer2.smtplib, "SMTP", broken)
    consumer2.send_email("5")
    assert "Failed to send email" in capsys.readouterr().out


def test_env_file_does_not_replace_real_variables(tmp_path, monkeypatch):
    import settings

    monkeypatch.setenv("AQ_TEST_A", "kept")
    monkeypatch.delenv("AQ_TEST_B", raising=False)
    (tmp_path / ".env").write_text("# note\nAQ_TEST_A=changed\nAQ_TEST_B = b=c \n")
    settings.load_env_file(tmp_path / ".env")
    assert (os.environ["AQ_TEST_A"], os.environ["AQ_TEST_B"]) == ("kept", "b=c")
    monkeypatch.delenv("AQ_TEST_B")


def test_missing_login_gives_a_clear_message(monkeypatch):
    import settings

    monkeypatch.delenv("RABBITMQ_PASSWORD", raising=False)
    with pytest.raises(SystemExit, match="RABBITMQ_PASSWORD is not set"):
        settings.required("RABBITMQ_PASSWORD")
