import streamlit as st
import plotly.graph_objects as go

from utils.data import (
    get_team_names,
    get_team_id,
    get_team_gamelog
)

from utils.charts import (
    create_scoring_trend_chart,
    BACKGROUND_COLOR,
    TEXT_COLOR,
    GRID_COLOR,
    CHART_HEIGHT,
    apply_chart_theme
)


def render():
    st.title("📈 Season Trends")
    st.markdown(
        "Track a team's scoring and performance across the 2025–26 season."
    )

    # ─────────────────── Sidebar Controls ───────────────────

    with st.sidebar:
        st.markdown("---")
        st.markdown("**Team Selection**")

        team_names = get_team_names()

        default_idx = (
            team_names.index("Los Angeles Lakers")
            if "Los Angeles Lakers" in team_names
            else 0
        )

        selected_team = st.selectbox(
            "Select Team",
            team_names,
            index=default_idx,
            key="trends_team"
        )

    # ─────────────────── Load Data ───────────────────

    team_id = get_team_id(selected_team)

    with st.spinner(f"Loading game log for {selected_team}..."):
        try:
            df = get_team_gamelog(team_id)
        except Exception as e:
            st.error(f"Failed to load game log: {e}")
            return

    if df.empty:
        st.warning("No game data found for this team.")
        return

    # ─────────────────── Summary Metrics ───────────────────

    wins = int((df["WL"] == "W").sum())
    losses = int((df["WL"] == "L").sum())

    ppg = float(df["PTS"].mean())
    rpg = float(df["REB"].mean())
    apg = float(df["AST"].mean())
    pm = float(df["PLUS_MINUS"].mean())

    c1, c2, c3, c4, c5 = st.columns(5)

    c1.metric("Record", f"{wins}-{losses}")
    c2.metric("PPG", f"{ppg:.1f}")
    c3.metric("RPG", f"{rpg:.1f}")
    c4.metric("APG", f"{apg:.1f}")
    c5.metric("Avg +/-", f"{pm:+.1f}")

    st.markdown("---")

    # ─────────────────── Main Scoring Chart ───────────────────

    fig = create_scoring_trend_chart(df, selected_team)

    st.plotly_chart(
        fig,
        width="stretch"
    )

    # ─────────────────── Secondary Stat Chart ───────────────────

    st.markdown("##### 📊 Explore Another Stat")

    stat_options = {
        "REB": "Rebounds",
        "AST": "Assists",
        "FG_PCT": "Field Goal %",
        "FG3_PCT": "3PT %",
        "PLUS_MINUS": "Plus / Minus"
    }

    stat_col = st.selectbox(
        "Statistic",
        options=list(stat_options.keys()),
        format_func=lambda x: stat_options[x],
        key="trends_stat"
    )

    fig2 = go.Figure()

    fig2.add_trace(
        go.Scatter(
            x=df["GAME_DATE"],
            y=df[stat_col],
            mode="lines+markers",
            line=dict(
                color="#38bdf8",
                width=2
            ),
            marker=dict(size=5),
            hovertemplate=(
                "<b>%{x}</b><br>"
                f"{stat_options[stat_col]}: "
                "%{y}<extra></extra>"
            )
        )
    )

    fig2 = apply_chart_theme(fig2)

    fig2.update_layout(
        height=CHART_HEIGHT,
        title=f"{selected_team} — {stat_options[stat_col]} by Game",
        title_font=dict(size=20),
        font=dict(color=TEXT_COLOR),
        margin=dict(l=20, r=20, t=60, b=20),
        xaxis=dict(
            title="Date",
            gridcolor=GRID_COLOR
        ),
        yaxis=dict(
            title=stat_options[stat_col],
            gridcolor=GRID_COLOR
        )
    )

    st.plotly_chart(
        fig2,
        width="stretch"
    )

    # ─────────────────── Raw Game Log ───────────────────

    with st.expander("📋 Full Game Log"):

        display_df = df[[
            "GAME_DATE",
            "MATCHUP",
            "WL",
            "PTS",
            "REB",
            "AST",
            "FG_PCT",
            "PLUS_MINUS"
        ]].copy()

        display_df["GAME_DATE"] = (
            display_df["GAME_DATE"]
            .dt.strftime("%b %d, %Y")
        )

        st.dataframe(
            display_df,
            width="stretch",
            hide_index=True
        )