import streamlit as st

from utils.data import (
    get_team_names,
    get_team_id,
    get_team_roster,
    get_shot_chart
)

from utils.charts import create_shot_chart


def render():

    st.title("🎯 Shot Chart")

    st.markdown(
        "Visualize every shot attempt for any player "
        "in the 2025–26 regular season."
    )

    # ─────────────────── Sidebar Controls ───────────────────

    with st.sidebar:

        st.markdown("---")
        st.markdown("**Select Player**")

        team_names = get_team_names()

        default_idx = (
            team_names.index("Los Angeles Lakers")
            if "Los Angeles Lakers" in team_names
            else 0
        )

        selected_team = st.selectbox(
            "Team",
            team_names,
            index=default_idx,
            key="sc_team"
        )

        team_id = get_team_id(selected_team)

        with st.spinner("Loading roster..."):

            try:
                roster = get_team_roster(team_id)

            except Exception as e:
                st.error(f"Roster error: {e}")
                return

        if roster.empty:
            st.warning("No roster data available.")
            return

        player_names = roster["PlayerName"].tolist()

        selected_player = st.selectbox(
            "Player",
            player_names,
            key="sc_player"
        )

    # ─────────────────── Player Info ───────────────────

    player_rows = roster[
        roster["PlayerName"] == selected_player
    ]

    if player_rows.empty:
        st.warning("Player not found.")
        return

    player_row = player_rows.iloc[0]

    col_info, col_spacer = st.columns([2, 3])

    with col_info:

        st.markdown(f"""
        **#{player_row['NUM']} {selected_player}**  
        {player_row['POSITION']} ·
        {player_row['HEIGHT']} ·
        {player_row['WEIGHT']} lbs ·
        Age {int(player_row['AGE'])}
        """)

    st.markdown("---")

    # ─────────────────── Load Shot Data ───────────────────

    player_id = int(player_row["PLAYER_ID"])

    with st.spinner(f"Loading shot chart for {selected_player}..."):

        try:
            df = get_shot_chart(player_id)

        except Exception as e:
            st.error(f"Failed to load shot chart: {e}")
            return

    if df.empty:
        st.warning("No shot data found for this player.")
        return

    # ─────────────────── Summary Metrics ───────────────────

    total = int(len(df))

    made = int(df["made"].sum())

    pct = made / total if total > 0 else 0

    twos = df[df["type"] == "2PT Field Goal"].copy()

    threes = df[df["type"] == "3PT Field Goal"].copy()

    two_pct = (
        float(twos["made"].mean())
        if len(twos) > 0 else 0
    )

    three_pct = (
        float(threes["made"].mean())
        if len(threes) > 0 else 0
    )

    avg_dist = float(df["distance"].mean())

    c1, c2, c3, c4, c5 = st.columns(5)

    c1.metric("FGA", total)
    c2.metric("FG%", f"{pct:.1%}")
    c3.metric("2P%", f"{two_pct:.1%}")
    c4.metric("3P%", f"{three_pct:.1%}")
    c5.metric("Avg Distance", f"{avg_dist:.1f} ft")

    # ─────────────────── Zone Filter ───────────────────

    zones = ["All Zones"] + sorted(
        df["zone"].dropna().unique().tolist()
    )

    selected_zone = st.selectbox(
        "Filter by Zone",
        zones,
        key="sc_zone"
    )

    if selected_zone == "All Zones":
        plot_df = df.copy()
    else:
        plot_df = df[df["zone"] == selected_zone].copy()

    # ─────────────────── Shot Chart ───────────────────

    fig = create_shot_chart(
        plot_df,
        selected_player
    )

    st.plotly_chart(
        fig,
        width="stretch"
    )

    # ─────────────────── Zone Breakdown ───────────────────

    with st.expander("📊 Breakdown by Zone"):

        zone_stats = (
            df.groupby("zone")
            .agg(
                FGA=("made", "count"),
                FGM=("made", "sum")
            )
            .assign(
                FG_PCT=lambda x: (
                    x["FGM"] / x["FGA"]
                ).round(3)
            )
            .sort_values(
                "FGA",
                ascending=False
            )
            .reset_index()
        )

        zone_stats.columns = [
            "Zone",
            "FGA",
            "FGM",
            "FG%"
        ]

        st.dataframe(
            zone_stats,
            width="stretch",
            hide_index=True
        )