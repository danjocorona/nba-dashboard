import streamlit as st

from utils.data import LAKERS_PURPLE, LAKERS_GOLD

# ─────────────────── PAGE CONFIG ──────────────────────────────────────

st.set_page_config(
    page_title="NBA Dashboard",
    page_icon="🏀",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ─────────────────── GLOBAL STYLES ──────────────────────────────────────

st.markdown(f"""
    <style>
        /* Use double braces for CSS rules */
        .block-container {{
            padding-top: 1.5rem;
        }}
 
        [data-testid="stSidebar"] {{
            background-color: #0E1117;
        }}
 
        [data-testid="stSidebar"] .stSelectbox label,
        [data-testid="stSidebar"] .stMarkdown {{
            color: #FAFAFA;
        }}
 
        /* Use single braces for your actual Python variable */
        .nav-label {{
            font-size: 0.72rem;
            letter-spacing: 0.1em;
            color: {LAKERS_GOLD};
            text-transform: uppercase;
            font-weight: 700;
        }}
 
        [data-testid="metric-container"] {{
            background-color: #1A1D27;
            border: 1px solid #2A2D3A;
            border-radius: 10px;
            padding: 16px 20px;
        }}
    </style>
""", unsafe_allow_html=True)

# ─────────────────── SIDEBAR NAVIGATION ──────────────────────────────────────

with st.sidebar:
    st.markdown("## 🏀 NBA Dashboard")
    st.markdown("---")

    st.markdown('<p class="nav-label">Navigation</p>', unsafe_allow_html=True)

    page = st.radio(
        label="Page",
        options=[
            "🏆  Standings",
            "📈  Season Trends",
            "👤  Player Stats",
            "🎯  Shot Chart",
        ],
        label_visibility="collapsed"
    )

    st.markdown("---")
    st.markdown(
        '<p style="font-size: 0.7rem; color: #555; text-align: center;">'
        'Data via nba_api · 2025-26 Season'
        '</p>',
        unsafe_allow_html=True
    )

# ─────────────────── PAGE ROUTING ──────────────────────────────────────

if "Standings" in page:
    from views.team_overview import render
    render()

elif "Season Trends" in page:
    from views.season_trends import render
    render()

elif "Player Stats" in page:
    from views.player_stats import render
    render()
 
elif "Shot Chart" in page:
    from views.shot_chart import render
    render()