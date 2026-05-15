import pandas as pd
import streamlit as st
from nba_api.stats.static import teams, players
from nba_api.stats.endpoints import (
    leaguestandings,
    teamgamelog,
    playercareerstats,
    commonteamroster,
    shotchartdetail,
    leaguedashplayerstats,
)

# ─────────────────── CONSTANTS ─────────────────────────────────

CURRENT_SEASON = "2025-26"
LAKERS_PURPLE = "#552583"
LAKERS_GOLD = "#FDB927"

# ─────────────────── TEAM HELPERS ──────────────────────────────

def get_all_teams():
    """
    Returns a list of all 30 NBA teams as dictionaries.
    Each dictionary has: id, full_name, abbreviation, nickname, city.
    This calls no API - it's a static lookup built into nba_api
    """
    return sorted(teams.get_teams(), key=lambda t: t['full_name'])

def get_team_id(team_name):
    """
    Given a full team name like 'Los Angeles Lakers',
    returns that team's NBA stats ID (e.g. 1610612747).
    Returns None if not found.
    """
    all_teams = teams.get_teams()
    matches = [t for t in all_teams if t['full_name'] == team_name]
    return matches[0]['id'] if matches else None

def get_team_names():
    """
    Returns a plain list of all 30 team full names, alphabetically sorted.
    Used to populate the team dropdown in the sidebar.
    """
    return [t['full_name'] for t in get_all_teams()]

# ─────────────────── STANDINGS ───────────────────────────────────

@st.cache_data(ttl=3600)
def get_standings():
    """
    Fetches the current NBA standings for the full league.
    Returns two DataFrames - one per conference - with coloumns:
    TeamName, WINS, LOSSES, WinPCT, GamesBehind, Conference.
    """
    raw = leaguestandings.LeagueStandings(
        season=CURRENT_SEASON,
        season_type="Regular Season"
    ).get_data_frames()[0]

    # Keep only the columns needed
    df = raw[[
        'TeamName',
        'Conference',
        'WINS',
        'LOSSES',
        'WinPCT',
        'ConferenceGamesBack',
        'strCurrentStreak',
        "L10"
    ]].copy()

    # Rename for cleaner display
    df = df.rename(columns={
        'ConferenceGamesBack': 'GB',
        'strCurrentStreak': 'Streak',
        'WinPCT': 'Win%'
    })

    # Convert wins and losses to integers
    df['WINS'] = df['WINS'].astype(int)
    df['LOSSES'] = df['LOSSES'].astype(int)

    # Split into conferences
    east = df[df['Conference'] == 'East'].reset_index(drop=True)
    west = df[df['Conference'] == 'West'].reset_index(drop=True)

    return east, west

# ─────────────────── TEAM GAME LOG ───────────────────────────────

@st.cache_data(ttl=3600)
def get_team_gamelog(team_id):
    """
    Fetches every game a team played this season.
    Returns a DataFrame with one row per game containing:
    date, opponent, win/loss, points scored, and key stats.

    Used by the Season Trends page to plot a team's
    performance over the course of the season.
    """
    raw = teamgamelog.TeamGameLog(
        team_id=team_id,
        season=CURRENT_SEASON,
        season_type_all_star="Regular Season"
    ).get_data_frames()[0]

    # Columns that actually exist
    available_cols = [
        'GAME_DATE',
        'MATCHUP',
        'WL',
        'PTS',
        'REB',
        'AST',
        'FG_PCT',
        'FG3_PCT',
        'FT_PCT'
    ]

    df = raw[available_cols].copy()

    # Safe fallback if PLUS_MINUS does not exist
    if 'PLUS_MINUS' in raw.columns:
        df['PLUS_MINUS'] = raw['PLUS_MINUS']
    else:
        df['PLUS_MINUS'] = 0

    # Convert date string to a real datetime object to
    # sort and plot it properly on a time axis
    df['GAME_DATE'] = pd.to_datetime(df['GAME_DATE'])

    # API returns games newest first so reverse the chart
    # to read left to right chronologically
    df = df.sort_values('GAME_DATE').reset_index(drop=True)

    # Rolling 5 game average for points
    # to smooth out single-game spikes
    df['PTS_ROLLING'] = (
        df['PTS']
        .rolling(window=5)
        .mean()
    )

    return df

# ─────────────────── TEAM ROSTER ─────────────────────────────────

@st.cache_data(ttl=3600)
def get_team_roster(team_id):
    """
    Fetches the current roster for a team.
    Returns a DataFrame with player names and their IDs.

    Used to populate the player dropdown when a user
    picks a team we show only players from that team.
    """

    raw = commonteamroster.CommonTeamRoster(
        team_id=team_id,
        season=CURRENT_SEASON
    ).get_data_frames()[0]

    df = raw[[
        'PLAYER',
        'PLAYER_ID',
        'NUM',
        'POSITION',
        'HEIGHT',
        'WEIGHT',
        'AGE'
    ]].copy()

    df = df.rename(columns={'PLAYER': 'PlayerName'})
    df = df.sort_values('PlayerName').reset_index(drop=True)

    return df

# ─────────────────── PLAYER STATS ────────────────────────────────

@st.cache_data(ttl=3600)
def get_player_stats(season=CURRENT_SEASON):
    """
    Fetches per-game stats for every player in the league
    for the given season. Returns a DataFrame with one row
    per player containing their key per-game averages.

    Used by the Player Stats page to build the sortable,
    filterable stats table.
    """
    raw = leaguedashplayerstats.LeagueDashPlayerStats(
        season=season,
        per_mode_detailed="PerGame",
        season_type_all_star="Regular Season"
    ).get_data_frames()[0]

    df = raw[[
        'PLAYER_ID',
        'PLAYER_NAME',
        'TEAM_ABBREVIATION',
        'GP',
        'PTS',
        'REB',
        'AST',
        'STL',
        'BLK',
        'TOV',
        'FG_PCT',
        'FG3_PCT',
        'FT_PCT',
        'PLUS_MINUS',
        'MIN'
    ]].copy()

    df = df.rename(columns={
        'PLAYER_NAME': 'Player',
        'TEAM_ABBREVIATION': 'Team',
        'GP': 'Games',
        'MIN': 'MPG',
        'TOV': 'TO',
        'PLUS_MINUS': '+/-'
    })

    for col in ['FG_PCT', 'FG3_PCT', 'FT_PCT']:
        df[col] = df[col].round(3)

    for col in ['PTS', 'REB', 'AST', 'STL', 'BLK', 'TO', 'MPG']:
        df[col] = df[col].round(1)

    # Only include players who played meaningful minutes
    # filters out two-way and end of bench players with
    # tiny sample sizes that would skew the stats table
    df = df[df['Games'] >= 10].reset_index(drop=True)
    
    return df

# ─────────────────── SHOT CHART DATA ─────────────────────────────

@st.cache_data(ttl=3600)
def get_shot_chart(player_id, season=CURRENT_SEASON):
    """
    Fetches every shot attempt by a player this season.
    Returns a DataFrame with one row per shot containing
    the court coordinates, shot type, and whether it went in.

    The NBA tracks shot location using an (x, y) coordinate
    system where the center of the basket is (0, 0).
    X ranges from -250 to 250 (left to right).
    Y ranges from -50 to 900 (baseline to halfcourt).

    Used by the Shot Chart page to plot makes and misses on a court diagram.
    """
    raw = shotchartdetail.ShotChartDetail(
        player_id=player_id,
        team_id=0,
        season_nullable=season,
        season_type_all_star="Regular Season",
        context_measure_simple="FGA"
    ).get_data_frames()[0]

    df = raw[[
        'LOC_X',
        'LOC_Y',
        'SHOT_MADE_FLAG',
        'SHOT_TYPE',
        'SHOT_ZONE_BASIC',
        'SHOT_ZONE_AREA',
        'SHOT_DISTANCE',
        'ACTION_TYPE'
    ]].copy()

    df = df.rename(columns={
        'LOC_X': 'x',
        'LOC_Y': 'y',
        'SHOT_MADE_FLAG': 'made',
        'SHOT_TYPE': 'type',
        'SHOT_ZONE_BASIC': 'zone',
        'SHOT_ZONE_AREA': 'area',
        'SHOT_DISTANCE': 'distance',
        'ACTION_TYPE': 'shot_type'
    })

    # made column comes in as 0/1 integer
    # convert to boolean for easier filtering later
    df['made'] = df['made'].astype(bool)

    # Add a lable column for chart tooltips
    # when user hovers over a dot they see
    # "Made" or "Missed" instead of True/False
    df['result'] = df['made'].map({True: 'Made', False: 'Missed'})

    return df