import pandas as pd
import streamlit as st

from utils.data import get_standings
from utils.charts import create_standings_chart


def render():
    st.title("🏆 NBA Standings")
    st.markdown("Current league standings for the 2025-26 regular season.")

    # ─────────────────── LOAD DATA ───────────────────

    with st.spinner("Loading standings..."):
        try:
            east, west = get_standings()

        except Exception as e:
            st.error(f"Failed to load standings: {e}")
            return

    # ─────────────────── CONFERENCE TABS ───────────────────

    tab_west, tab_east = st.tabs([
        "🌴 Western Conference",
        "🗽 Eastern Conference"
    ])

    # ─────────────────── WEST ───────────────────

    with tab_west:

        col_chart, col_table = st.columns([1.4, 1], gap="large")

        with col_chart:
            fig = create_standings_chart(west, "Western")

            st.plotly_chart(
                fig,
                width="stretch"
            )

        with col_table:
            st.markdown("##### West Standings")

            st.dataframe(
                west[[
                    "TeamName",
                    "WINS",
                    "LOSSES",
                    "Win%",
                    "GB",
                    "Streak",
                    "L10"
                ]].reset_index(drop=True),

                width="stretch",
                hide_index=True
            )

    # ─────────────────── EAST ───────────────────

    with tab_east:

        col_chart, col_table = st.columns([1.4, 1], gap="large")

        with col_chart:
            fig = create_standings_chart(east, "Eastern")

            st.plotly_chart(
                fig,
                width="stretch"
            )

        with col_table:
            st.markdown("##### East Standings")

            st.dataframe(
                east[[
                    "TeamName",
                    "WINS",
                    "LOSSES",
                    "Win%",
                    "GB",
                    "Streak",
                    "L10"
                ]].reset_index(drop=True),

                width="stretch",
                hide_index=True
            )

    # ─────────────────── QUICK STATS ───────────────────

    st.markdown("---")
    st.markdown("##### 📌 Quick League Stats")

    # Combine both conferences into one dataframe
    # ignore_index=True prevents duplicate indexes
    combined = pd.concat(
        [west, east],
        ignore_index=True
    )

    # League leaders
    best_record = combined.loc[combined["Win%"].idxmax()]
    most_wins = combined.loc[combined["WINS"].idxmax()]
    most_losses = combined.loc[combined["LOSSES"].idxmax()]

    # Metric cards
    c1, c2, c3 = st.columns(3)

    c1.metric(
        "Best Win %",
        f"{best_record['Win%']:.3f}",
        best_record["TeamName"]
    )

    c2.metric(
        "Most Wins",
        int(most_wins["WINS"]),
        most_wins["TeamName"]
    )

    c3.metric(
        "Most Losses",
        int(most_losses["LOSSES"]),
        most_losses["TeamName"]
    )