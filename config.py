"""Central, server-side configuration. Secret values are never hardcoded or logged."""
import os

os.environ.setdefault("CREWAI_DISABLE_TELEMETRY", "true")


def get_secret(name: str, default: str = "") -> str:
    """Read a secret from environment variables or Streamlit Secrets without exposing it."""
    value = os.getenv(name)
    if not value:
        try:
            import streamlit as st
            value = st.secrets.get(name, default)
        except Exception:
            value = default
    cleaned = str(value).strip()
    if cleaned and not os.getenv(name):
        os.environ[name] = cleaned
    return cleaned


def sync_secrets() -> None:
    """Load secrets from Streamlit's encrypted Secrets store into runtime memory."""
    for key in ("GEMINI_API_KEY", "GOOGLE_API_KEY", "TAVILY_API_KEY", "GEMINI_MODEL"):
        get_secret(key)
    if os.getenv("GEMINI_API_KEY") and not os.getenv("GOOGLE_API_KEY"):
        os.environ["GOOGLE_API_KEY"] = os.environ["GEMINI_API_KEY"]


def status() -> dict:
    """Return True/False availability flags without ever revealing the actual keys."""
    sync_secrets()
    return {k: bool(get_secret(f"{k.upper()}_API_KEY")) for k in ("gemini", "tavily")}


def model_name() -> str:
    """Return the normalized Gemini model ID with the required provider prefix."""
    sync_secrets()
    raw = get_secret("GEMINI_MODEL", "gemini/gemini-3.8-flash")
    if raw.startswith("models/"):
        raw = raw.replace("models/", "gemini/", 1)
    elif not raw.startswith("gemini/"):
        raw = f"gemini/{raw}"
    return raw


sync_secrets()
