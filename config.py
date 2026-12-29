"""Central, server-side configuration. Secret values are never logged or shown."""
import os

os.environ.setdefault("CREWAI_DISABLE_TELEMETRY", "true")


def get_secret(name: str, default: str = "") -> str:
    value = os.getenv(name)
    if not value:
        try:
            import streamlit as st
            value = st.secrets.get(name, default)
        except Exception:  # no secrets file
            value = default
    return str(value).strip()


def status() -> dict:
    return {k: bool(get_secret(f"{k.upper()}_API_KEY")) for k in ("gemini", "tavily")}


def model_name() -> str:
    return get_secret("GEMINI_MODEL", "gemini-3.8-flash")
