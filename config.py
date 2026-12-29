
"""Central, server-side configuration. Secret values are never hardcoded or logged."""

import os

os.environ.setdefault("CREWAI_DISABLE_TELEMETRY", "true")


def get_secret(name: str, default: str = "") -> str:
    """Read secrets without exposing their values."""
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
    """Load Streamlit secrets into runtime environment."""
    for key in (
        "GEMINI_API_KEY",
        "GOOGLE_API_KEY",
        "TAVILY_API_KEY",
        "GEMINI_MODEL",
    ):
        get_secret(key)

    if os.getenv("GEMINI_API_KEY") and not os.getenv("GOOGLE_API_KEY"):
        os.environ["GOOGLE_API_KEY"] = os.environ["GEMINI_API_KEY"]


def status() -> dict:
    """Check API credential availability."""
    sync_secrets()

    return {
        "gemini": bool(get_secret("GOOGLE_API_KEY")),
        "tavily": bool(get_secret("TAVILY_API_KEY")),
    }


def model_name() -> str:
    """Return exactly one Gemini provider prefix."""
    sync_secrets()

    raw = get_secret(
        "GEMINI_MODEL",
        "gemini-3.8-flash"
    )

    raw = raw.strip()

    # Remove repeated provider prefixes.
    while raw.startswith("gemini/"):
        raw = raw[len("gemini/"):]

    if raw.startswith("models/"):
        raw = raw[len("models/"):]

    if not raw:
        raw = "gemini-3.8-flash"

    return f"gemini/{raw}"


sync_secrets()
