import logging
from datetime import datetime

import streamlit as st
from streamlit_folium import st_folium

import config
from utils.map_utils import collect_points, make_map
from utils.memory import build_context, update_trip

st.set_page_config(
    page_title="TravelMate AI | Your Intelligent Travel Companion",
    page_icon="assets/logo.png",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------------------------------------------------------------------
# Brand system and responsive styling
# ---------------------------------------------------------------------
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Manrope:wght@500;600;700;800&display=swap');

    :root {
        --tm-green: #116b56;
        --tm-green-dark: #0b4f40;
        --tm-mint: #e8f5f0;
        --tm-ink: #172b27;
        --tm-muted: #71817c;
        --tm-line: #e4ece8;
        --tm-bg: #f6f9f7;
    }

    html, body, [class*="css"] {
        font-family: 'DM Sans', sans-serif;
    }
    .stApp {
        background:
          radial-gradient(circle at 82% 5%, rgba(190, 230, 215, .23), transparent 26rem),
          var(--tm-bg);
        color: var(--tm-ink);
    }
    [data-testid="stHeader"] { background: rgba(246,249,247,.88); }
    [data-testid="stAppViewContainer"] .main .block-container {
        max-width: 1240px;
        padding-top: 1.7rem;
        padding-bottom: 7rem;
    }
    h1, h2, h3, h4 {
        font-family: 'Manrope', sans-serif !important;
        color: var(--tm-ink);
        letter-spacing: -.035em;
    }
    h1 { font-weight: 800 !important; }
    h2, h3 { font-weight: 700 !important; }
    p, li { color: #43534e; }
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #ffffff 0%, #f4f9f6 100%);
        border-right: 1px solid var(--tm-line);
    }
    [data-testid="stSidebar"] > div:first-child { padding-top: 1.2rem; }
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p { font-size: .91rem; }
    .brand-row {
        display:flex; align-items:center; gap:12px; margin: 0 0 1.3rem 0;
    }
    .brand-mark {
        width:48px; height:48px; border-radius:16px;
        display:flex; align-items:center; justify-content:center;
        color:white; font-size:24px; font-weight:800;
        background:linear-gradient(145deg,#16866a,#075440);
        box-shadow:0 8px 20px rgba(17,107,86,.20);
    }
    .brand-name { font-family:'Manrope',sans-serif; font-size:1.13rem; font-weight:800; color:#123b30; line-height:1.1; }
    .brand-tag { font-size:.72rem; color:#80918a; margin-top:4px; }
    .section-eyebrow {
        text-transform:uppercase; letter-spacing:.13em; font-size:.68rem;
        font-weight:800; color:#168064; margin-bottom:.55rem;
    }
    .hero {
        position:relative; overflow:hidden; border-radius:26px;
        padding: clamp(1.5rem, 4vw, 3.2rem);
        background:linear-gradient(118deg,#0a4e3e 0%,#116b56 54%,#238b70 100%);
        color:white; margin: .2rem 0 1.45rem 0;
        box-shadow:0 18px 45px rgba(13,91,69,.15);
    }
    .hero:after {
        content:'✈'; position:absolute; right:5%; top:4%;
        font-size:clamp(5rem,12vw,9rem); opacity:.09; transform:rotate(-17deg);
    }
    .hero h1 { color:white !important; font-size:clamp(2rem,4vw,3.35rem); line-height:1.08; margin:.3rem 0 .8rem 0; max-width:720px; }
    .hero p { color:rgba(255,255,255,.82); font-size:1rem; max-width:650px; margin:0; line-height:1.65; }
    .hero-kicker {
        color:#bcebd9; text-transform:uppercase; letter-spacing:.16em;
        font-size:.7rem; font-weight:800;
    }
    .hero-foot { margin-top:1.35rem; color:#d6f2e7; font-size:.78rem; }
    .status-pill {
        display:inline-flex; align-items:center; gap:7px; border-radius:999px;
        background:#e8f6ef; color:#147451; padding:7px 12px;
        font-size:.75rem; font-weight:700; border:1px solid #d3ebdd;
    }
    .status-dot { width:7px; height:7px; background:#20a36e; border-radius:50%; display:inline-block; }
    .feature-card {
        min-height:154px; padding:18px 18px 14px 18px; border-radius:19px;
        border:1px solid #e3ece7; background:rgba(255,255,255,.92);
        box-shadow:0 5px 18px rgba(30,67,52,.035);
        transition:transform .18s ease, box-shadow .18s ease;
        margin-bottom:8px;
    }
    .feature-icon {
        display:flex; align-items:center; justify-content:center;
        width:42px; height:42px; border-radius:13px; background:#eaf6f0;
        font-size:21px; margin-bottom:12px;
    }
    .feature-title { font-weight:800; color:#183b30; font-size:1rem; margin-bottom:4px; }
    .feature-desc { color:#75857e; font-size:.78rem; line-height:1.45; min-height:34px; }
    .section-heading { font-family:'Manrope',sans-serif; font-weight:800; font-size:1.22rem; color:#193a30; margin:.2rem 0 .2rem 0; }
    .section-sub { color:#7c8c85; font-size:.84rem; margin-bottom:.8rem; }
    .stButton > button {
        border-radius:12px; border:1px solid #dce8e2; color:#17644f;
        background:#fff; font-weight:700; min-height:2.55rem;
        transition:all .18s ease;
    }
    .stButton > button:hover {
        color:#fff; border-color:#116b56; background:#116b56;
        box-shadow:0 7px 18px rgba(17,107,86,.13);
    }
    [data-testid="stChatInput"] {
        border:1px solid #d9e7df !important; border-radius:18px !important;
        box-shadow:0 8px 30px rgba(28,66,48,.07) !important;
        background:#fff !important;
    }
    [data-testid="stChatMessage"] {
        border:1px solid #e7eeea; border-radius:18px;
        padding:1rem 1.1rem; margin-bottom:.8rem;
        background:rgba(255,255,255,.85);
    }
    [data-testid="stMetric"] {
        background:white; border:1px solid #e3ece7; padding:14px 16px;
        border-radius:16px; box-shadow:0 4px 14px rgba(25,65,48,.035);
    }
    [data-testid="stMetricLabel"] { color:#73847d !important; }
    [data-testid="stMetricValue"] { color:#135b48 !important; font-family:'Manrope',sans-serif; }
    [data-testid="stVerticalBlockBorderWrapper"] {
        border-radius:18px; border-color:#e3ece7; background:#fff;
    }
    [data-testid="stTabs"] button { font-weight:700; }
    [data-testid="stExpander"] {
        border:1px solid #e3ece7; border-radius:14px; background:rgba(255,255,255,.8);
    }
    .chat-intro {
        border:1px solid #e2ece6; background:white; border-radius:18px;
        padding:1rem 1.2rem; color:#52645c; margin:.5rem 0 1rem 0;
    }
    .mini-label { color:#809089; font-size:.72rem; font-weight:700; text-transform:uppercase; letter-spacing:.1em; }
    .day-card {
        border:1px solid #e2ece7; border-radius:16px; padding:15px 17px;
        background:white; margin-bottom:10px;
    }
    .day-title { color:#145b48; font-weight:800; font-size:1rem; margin-bottom:8px; }
    .stop-line { border-left:2px solid #b7dfce; padding:2px 0 8px 12px; margin-left:5px; color:#43564d; }
    .stop-time { color:#168064; font-size:.75rem; font-weight:800; }
    .source-link { font-size:.85rem; }
    .footer-note { text-align:center; color:#94a29b; font-size:.72rem; padding:1.5rem 0 .5rem; }
    @media (max-width: 760px) {
        [data-testid="stAppViewContainer"] .main .block-container { padding-left:1rem; padding-right:1rem; }
        .hero { border-radius:20px; }
    }
    </style>
    """,
    unsafe_allow_html=True,
)

CARDS = [
    ("🧭", "Plan my trip", "A tailored journey built around your budget, interests and time.",
     "Plan a 3-day trip to Islamabad with a budget of 25,000 PKR. I like history and nature."),
    ("🏛️", "Explore attractions", "Find landmarks, local favourites and places worth discovering.",
     "Show me historical attractions and good food spots in Lahore."),
    ("☀️", "Check weather", "Review current conditions and the forecast before you travel.",
     "What is the weather forecast for Murree?"),
    ("🗓️", "Build an itinerary", "Turn your travel ideas into a practical day-by-day plan.",
     "Build a relaxed 2-day itinerary for Multan."),
]


def new_chat():
    st.session_state.chats.append({"messages": [], "trip": {}})
    st.session_state.active = len(st.session_state.chats) - 1


def open_chat(i):
    st.session_state.active = i


def clear_chat():
    st.session_state.chats[st.session_state.active] = {"messages": [], "trip": {}}


def suggest(text):
    st.session_state.prompt = text


if "chats" not in st.session_state:
    st.session_state.chats = []
    new_chat()

chat = st.session_state.chats[st.session_state.active]
ready = config.status()

# ---------------------------------------------------------------------
# Sidebar
# ---------------------------------------------------------------------
with st.sidebar:
    st.markdown(
        """
        <div class="brand-row">
          <div class="brand-mark">✈</div>
          <div>
            <div class="brand-name">TravelMate AI</div>
            <div class="brand-tag">Your intelligent travel companion</div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.button("＋  Start a new journey", on_click=new_chat, use_container_width=True, type="primary")
    st.markdown("<div style='height:12px'></div><div class='mini-label'>Your conversations</div>", unsafe_allow_html=True)
    if not any(c["messages"] for c in st.session_state.chats):
        st.caption("Your recent conversations will appear here.")
    for i, c in reversed(list(enumerate(st.session_state.chats))):
        if c["messages"]:
            first = c["messages"][0]["content"].replace("\n", " ")
            title = first[:29] + ("…" if len(first) > 29 else "")
            st.button("▤  " + title, key=f"chat_{i}", on_click=open_chat, args=(i,), use_container_width=True)

    st.markdown("---")
    st.markdown("<div class='mini-label'>Service status</div>", unsafe_allow_html=True)
    for name, label in (("gemini", "Gemini AI"), ("tavily", "Tavily Search")):
        if ready[name]:
            st.markdown(f"<div style='padding:5px 0;color:#267b5e;font-size:.85rem'>● &nbsp;{label} <span style='color:#8a9992'>· configured</span></div>", unsafe_allow_html=True)
        else:
            st.markdown(f"<div style='padding:5px 0;color:#b56b36;font-size:.85rem'>● &nbsp;{label} <span style='color:#8a9992'>· setup needed</span></div>", unsafe_allow_html=True)
    st.markdown("<div style='padding:5px 0;color:#267b5e;font-size:.85rem'>● &nbsp;Open-Meteo <span style='color:#8a9992'>· available</span></div>", unsafe_allow_html=True)
    st.caption("Status indicates whether credentials are configured. Live connectivity is checked when a service is used.")
    with st.expander("About TravelMate AI"):
        st.write(
            "TravelMate AI combines one CrewAI travel-planning agent with Gemini, "
            "web search, live weather and itinerary tools. Conversation history is "
            "held in the current Streamlit session."
        )
        st.caption("Discover. Explore. Plan. Travel Smarter.")

# ---------------------------------------------------------------------
# Helpers for rendering rich tool results
# ---------------------------------------------------------------------
def show_extras(msg, key):
    weather = msg.get("weather")
    plan = msg.get("itinerary")
    points = msg.get("points")

    if weather:
        st.markdown("<div class='section-heading'>Weather snapshot</div>", unsafe_allow_html=True)
        st.caption(f"{weather['place']['name']}, {weather['place']['country']} · {weather['condition']} · {weather['observed_at']} ({weather['timezone']})")
        a, b, c, d = st.columns(4)
        a.metric("Temperature", f"{weather['temp_c']}°C", help="Current temperature")
        b.metric("Feels like", f"{weather['feels_like_c']}°C")
        c.metric("Wind", f"{weather['wind_kmh']} km/h")
        d.metric("Precipitation", f"{weather['precipitation_mm']} mm")
        st.info("Travel note: " + weather["advice"])
        with st.expander("Explore the 7-day forecast"):
            st.dataframe(weather["forecast"], hide_index=True, use_container_width=True)

    if plan:
        st.markdown("<div class='section-heading'>Your travel itinerary</div>", unsafe_allow_html=True)
        st.caption(f"{plan['destination']} · {plan['days']} days" +
                   (f" · Budget: PKR {plan['budget_pkr']:,.0f}" if plan.get("budget_pkr") else ""))
        tabs = st.tabs([f"Day {d['day']}" for d in plan["plan"]])
        for tab, day in zip(tabs, plan["plan"]):
            with tab:
                if day["stops"]:
                    for stop in day["stops"]:
                        st.markdown(
                            f"""<div class="stop-line">
                            <div class="stop-time">{stop['start']} · APPROX. {stop['hours']} HOURS</div>
                            <div style="font-weight:700;color:#29463b">{stop['name']}</div>
                            </div>""",
                            unsafe_allow_html=True,
                        )
                else:
                    st.caption("Keep this day flexible for free time or departure.")
                if day["note"]:
                    st.caption(day["note"])
        if plan.get("budget_split_estimate"):
            with st.expander("Estimated budget breakdown"):
                st.caption("Planning estimates only; confirm actual prices before travelling.")
                st.table(plan["budget_split_estimate"])

    if points:
        st.markdown("<div class='section-heading'>Explore on the map</div>", unsafe_allow_html=True)
        st_folium(
            make_map(points),
            height=390,
            use_container_width=True,
            returned_objects=[],
            key=f"map_{key}",
        )

    if msg.get("sources"):
        with st.expander(f"Research sources · {len(msg['sources'])}"):
            unique = {s["url"]: s["title"] for s in msg["sources"] if s.get("url")}
            for url, title in unique.items():
                safe_title = title.replace("[", "(").replace("]", ")")
                st.markdown(f"- [{safe_title}]({url})")


# ---------------------------------------------------------------------
# Main content
# ---------------------------------------------------------------------
if not chat["messages"]:
    left, right = st.columns([5, 1])
    with left:
        st.markdown("<div class='status-pill'><span class='status-dot'></span> YOUR AI TRAVEL COMPANION</div>", unsafe_allow_html=True)
    with right:
        st.markdown(
            f"<div style='text-align:right;color:#87958e;font-size:.75rem;padding-top:7px'>{datetime.now().strftime('%A, %d %b %Y')}</div>",
            unsafe_allow_html=True,
        )

    st.markdown(
        """
        <section class="hero">
          <div class="hero-kicker">Travel planning, reimagined</div>
          <h1>Where would you like<br>to go next?</h1>
          <p>From your first idea to a day-by-day itinerary, plan smarter with an AI travel companion that helps you discover places, check the forecast and shape a journey around you.</p>
          <div class="hero-foot">✦ &nbsp;Discover destinations &nbsp; · &nbsp; Explore attractions &nbsp; · &nbsp; Travel with confidence</div>
        </section>
        """,
        unsafe_allow_html=True,
    )

    st.markdown("<div class='section-heading'>What would you like to do?</div>", unsafe_allow_html=True)
    st.markdown("<div class='section-sub'>Choose a starting point or simply ask TravelMate anything.</div>", unsafe_allow_html=True)

    cols = st.columns(4, gap="medium")
    for i, (icon, title, desc, prompt) in enumerate(CARDS):
        with cols[i]:
            st.markdown(
                f"""
                <div class="feature-card">
                  <div class="feature-icon">{icon}</div>
                  <div class="feature-title">{title}</div>
                  <div class="feature-desc">{desc}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
            st.button("Try this →", key=f"feature_{i}", on_click=suggest, args=(prompt,), use_container_width=True)

    st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)
    st.markdown("<div class='section-heading'>Popular ways to start</div>", unsafe_allow_html=True)
    q1, q2, q3 = st.columns(3)
    with q1:
        st.button("🏔️  Weekend mountain escape", on_click=suggest,
                  args=("Plan a weekend trip to the mountains with scenic places and a moderate budget.",), use_container_width=True)
    with q2:
        st.button("🏛️  Explore cultural heritage", on_click=suggest,
                  args=("Find important historical and cultural attractions in Lahore.",), use_container_width=True)
    with q3:
        st.button("🌦️  Check destination weather", on_click=suggest,
                  args=("Check the current weather and 7-day forecast for Islamabad.",), use_container_width=True)

    if not ready["gemini"]:
        st.warning("TravelMate AI needs an administrator to configure the Gemini API key in Streamlit Secrets before chat can be used.")
    elif not ready["tavily"]:
        st.info("Gemini is configured. Live web destination search will be unavailable until the administrator adds the Tavily API key.")

else:
    st.markdown(
        """
        <div style="display:flex;align-items:center;justify-content:space-between;gap:12px;margin-bottom:1rem">
          <div>
            <div class="mini-label">Your travel workspace</div>
            <div class="section-heading" style="font-size:1.45rem">Let's plan your journey</div>
          </div>
          <div class="status-pill"><span class="status-dot"></span> AI ASSISTANT</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    top_a, top_b = st.columns([5, 1])
    with top_b:
        st.button("Clear conversation", on_click=clear_chat, use_container_width=True)

    for n, m in enumerate(chat["messages"]):
        with st.chat_message(m["role"], avatar="🧭" if m["role"] == "assistant" else "🙂"):
            st.markdown(m["content"])
            if m["role"] == "assistant":
                show_extras(m, f"{st.session_state.active}-{n}")

# Chat input is always available when Gemini is configured.
if not ready["gemini"] and chat["messages"]:
    st.warning("The administrator needs to configure Gemini before you can send another message.")

if text := st.chat_input(
    "Tell me where you want to go, or ask a travel question...",
    key="prompt",
    disabled=not ready["gemini"],
    max_chars=2000,
):
    context = build_context(chat["messages"], chat["trip"])
    chat["messages"].append({"role": "user", "content": text})
    try:
        with st.spinner("TravelMate is researching and planning your answer..."):
            from agents.travel_agent import run_agent
            answer, store = run_agent(text, context)
            chat["trip"] = update_trip(chat["trip"], store)
            reply = {"role": "assistant", "content": answer, **store}
            if plan := store.get("itinerary"):
                reply["points"] = collect_points(plan["destination"], plan["plan"])
    except Exception as e:
        logging.error("Agent run failed: %s", type(e).__name__)
        reply = {
            "role": "assistant",
            "content": (
                "I couldn't complete that request right now. Please try again shortly. "
                "If the problem continues, the administrator should check the Gemini model, "
                "API configuration, service quota and application logs."
            ),
        }
    chat["messages"].append(reply)
    st.rerun()

st.markdown(
    "<div class='footer-note'>TRAVELMATE AI &nbsp;·&nbsp; DISCOVER. EXPLORE. PLAN. TRAVEL SMARTER.</div>",
    unsafe_allow_html=True,
)
