import streamlit as st

from utils.data import get_player_stats
from utils.charts import create_player_scatter


def render():

    st.title("👤 Player Stats")

    st.markdown(
        "Per-game averages for all NBA players "
        "in the 2025–26 regular season "
        "(minimum 10 games played)."
    )

    # ─────────────────── LOAD DATA ───────────────────

    with st.spinner("Loading player stats..."):

        try:
            df = get_player_stats()

        except Exception as e:
            st.error(f"Failed to load player stats: {e}")
            return

    # ─────────────────── SIDEBAR FILTERS ───────────────────

    with st.sidebar:

        st.markdown("---")
        st.markdown("### Player Filters")

        teams = sorted(df["Team"].unique().tolist())

        selected_teams = st.multiselect(
            "Teams",
            options=teams,
            placeholder="All teams",
            key="ps_teams"
        )

        min_ppg = st.slider(
            "Minimum Points Per Game",
            min_value=0.0,
            max_value=40.0,
            value=0.0,
            step=0.5,
            key="ps_ppg"
        )

        min_gp = st.slider(
            "Minimum Games Played",
            min_value=10,
            max_value=82,
            value=10,
            step=1,
            key="ps_gp"
        )

    # ─────────────────── APPLY FILTERS ───────────────────

    filtered = df.copy()

    if selected_teams:
        filtered = filtered[
            filtered["Team"].isin(selected_teams)
        ]

    filtered = filtered[
        (filtered["PTS"] >= min_ppg) &
        (filtered["Games"] >= min_gp)
    ]

    filtered = filtered.reset_index(drop=True)

    # ─────────────────── EMPTY STATE ───────────────────

    if filtered.empty:
        st.warning("No players match the selected filters.")
        return

    # ─────────────────── LEAGUE LEADERS ───────────────────

    st.markdown("##### 🏅 League Leaders (Filtered)")

    c1, c2, c3, c4 = st.columns(4)

    top_pts = filtered.loc[filtered["PTS"].idxmax()]
    top_ast = filtered.loc[filtered["AST"].idxmax()]
    top_reb = filtered.loc[filtered["REB"].idxmax()]
    top_stl = filtered.loc[filtered["STL"].idxmax()]

    c1.metric(
        "Scoring",
        f"{top_pts['PTS']:.1f} PPG",
        top_pts["Player"]
    )

    c2.metric(
        "Assists",
        f"{top_ast['AST']:.1f} APG",
        top_ast["Player"]
    )

    c3.metric(
        "Rebounds",
        f"{top_reb['REB']:.1f} RPG",
        top_reb["Player"]
    )

    c4.metric(
        "Steals",
        f"{top_stl['STL']:.1f} SPG",
        top_stl["Player"]
    )

    # ─────────────────── STATS TABLE ───────────────────

    st.markdown("---")

    st.markdown(
        f"##### 📋 Stats Table — {len(filtered)} Players"
    )

    sort_by = st.selectbox(
        "Sort By",
        options=[
            "PTS",
            "AST",
            "REB",
            "STL",
            "BLK",
            "+/-",
            "FG_PCT",
            "FG3_PCT",
            "MPG"
        ],
        index=0,
        key="ps_sort"
    )

    display = (
        filtered
        .sort_values(sort_by, ascending=False)
        .reset_index(drop=True)
    )

    # Ranking column starts at 1
    display.index += 1

    st.dataframe(

        display[[
            "Player",
            "Team",
            "Games",
            "MPG",
            "PTS",
            "REB",
            "AST",
            "STL",
            "BLK",
            "TO",
            "FG_PCT",
            "FG3_PCT",
            "FT_PCT",
            "+/-"
        ]],

        width="stretch",
        hide_index=False
    )

    # ─────────────────── SCATTER PLOT ───────────────────

    st.markdown("---")

    st.markdown(
        "##### 📊 Production Comparison"
    )

    st.caption(
        "Points vs. Assists • Bubble size represents rebounds"
    )

    if len(filtered) < 2:

        st.info(
            "Select more players to generate the scatter plot."
        )

    else:

        fig = create_player_scatter(filtered)

        st.plotly_chart(
            fig,
            width="stretch"
        )