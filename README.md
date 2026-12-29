# TravelMate AI
Your Intelligent Travel Companion. Discover. Explore. Plan. Travel Smarter.

## How it works
Streamlit (`app.py`) sends your message, recent history and current trip to one CrewAI agent
(`agents/travel_agent.py`). Gemini chooses tools: Tavily search finds places, Open-Meteo gives weather,
and the Python itinerary tool schedules the places. The app renders the answer, weather metrics, day tabs
and a Folium map. Map coordinates come from Open-Meteo (city) and OpenStreetMap (stops); unfound stops get no marker.

## Run locally (Python 3.12)
    python -m venv .venv
    source .venv/bin/activate      # Windows: .venv\Scripts\activate
    pip install -r requirements.txt
    cp .streamlit/secrets.toml.example .streamlit/secrets.toml   # add your keys
    streamlit run app.py
    python -m pytest

## Deploy on Streamlit Community Cloud
1. Push this folder's contents to GitHub (never commit `secrets.toml`).
2. Create an app, pick the repository, set the entry point to `app.py` and Python to 3.12.
3. In Advanced settings or Settings, Secrets, add `GEMINI_API_KEY` and `TAVILY_API_KEY`.
4. Deploy, then test a trip plan, a follow-up and a weather request.

## Security
Keys are read server-side by `config.py`, never shown, stored in session state or logged. Errors are generic.

## Notes
Set `GEMINI_MODEL` to change the model. History is not permanent. Times and budget splits are estimates.
A public deployment uses your API quota.

## Interface
The Streamlit interface uses a responsive emerald-and-white travel dashboard, interactive feature prompts, conversation history, weather metrics, itinerary day tabs, source links and an interactive map. API credentials remain server-side in Streamlit Secrets.
