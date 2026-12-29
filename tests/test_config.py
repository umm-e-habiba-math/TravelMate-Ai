import config


def test_status_is_boolean_only(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "secret-value")
    assert config.status()["gemini"] is True
    assert "secret-value" not in str(config.status())
