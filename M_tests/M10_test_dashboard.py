import os
from pathlib import Path

import pytest

pytest.importorskip("streamlit")
from streamlit.testing.v1 import AppTest

ROOT = Path(__file__).resolve().parents[1]


def test_dashboard_requires_password_and_renders(monkeypatch, tmp_path):
    monkeypatch.setenv("API_MANAGER_ADMIN_PASSWORD", "pw-123456")
    monkeypatch.setenv("API_MANAGER_DB", str(tmp_path / "d.db"))
    monkeypatch.setenv("API_MANAGER_CONFIG", str(ROOT / "config/providers.example.json"))
    at = AppTest.from_file(str(ROOT / "K_app/K1_admin_dashboard.py"), default_timeout=30).run()
    assert not at.exception and at.text_input[0].label == "Admin password"
    assert len(at.tabs) == 0                                 # nothing is shown before login
    at.session_state["ok"] = True
    at.run()
    assert not at.exception, at.exception
    assert [t.label for t in at.tabs] == ["Overview", "Providers & keys", "Usage", "Failover history", "Jobs", "Admin"]
