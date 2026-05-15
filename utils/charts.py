import plotly.express as px
import plotly.graph_objects as go

from utils.data import LAKERS_PURPLE, LAKERS_GOLD

# ─────────────────── GLOBAL CHART THEME ──────────────────────────────────────────

CHART_HEIGHT = 600

BACKGROUND_COLOR = "#0E1117"
TEXT_COLOR = "#FAFAFA"
GRID_COLOR = "#333333"

# ─────────────────── STANDINGS BAR CHART ─────────────────────────────────────────

def create_standings_chart(df, conference):
    """
    Creates a horizontal bar chart showing team wins.

    Parameters
    ----------
    df : DataFrame
        Conference standings DataFrame.
    conference : str
        "East" or "West for the chart title.

    Returns
    ----------
    Plotly Figure
    """
    fig = px.bar(
        df,
        x='WINS',
        y='TeamName',
        orientation='h',
        text='WINS',
        color='WINS',
        color_continuous_scale=[
            LAKERS_PURPLE,
            LAKERS_GOLD
        ]
    )

    # Highest wins at the top instead of bottom
    fig.update_yaxes(autorange="reversed")

    fig.update_layout(
        title=f"{conference} Conference Standings",
        height=CHART_HEIGHT,

        plot_bgcolor=BACKGROUND_COLOR,
        paper_bgcolor=BACKGROUND_COLOR,

        font=dict(
            color=TEXT_COLOR,
            size=14
        ),

        title_font=dict(
            size=24
        ),

        xaxis=dict(
            title="Wins",
            gridcolor=GRID_COLOR
        ),

        yaxis=dict(
            title=""
        ),

        coloraxis_showscale=False,
        margin=dict(l=20, r=20, t=60, b=20)
    )

    fig.update_traces(
        textposition='outside',
        hovertemplate=
        "<b>&{y}</b><br>" +
        "Wins: %{x}<br>" +
        "<extra></extra>"
    )

    return fig

# ─────────────────── TEAM SCORING TREND CHART ─────────────────────────────────────

def create_scoring_trend_chart(df, team_name):
    """
    Creates a rolling points-per-game trend line
    across the season.

    Parameters
    ----------
    df : DataFrame
        Team game log DataFrame.
    team_name : str
        Team name for the chart title.

    Returns
    ----------
    Plotly Figure
    """
    fig = go.Figure()

    # Raw game-by-game scoring
    fig.add_trace(
        go.Scatter(
            x=df['GAME_DATE'],
            y=df['PTS'],
            mode='lines+markers',
            name='Points Per Game',
            opacity=0.35,
            hovertemplate=
            "<b>%{x}</b><br>" +
            "Points: %{y}<br>" +
            "<extra></extra>"
        )
    )

    # Rolling average trend line
    fig.add_trace(
        go.Scatter(
            x=df['GAME_DATE'],
            y=df['PTS_ROLLING'],
            mode='lines',
            name='5-Game Rolling Average',
            line=dict(
                color=LAKERS_GOLD,
                width=4
            ),
            hovertemplate=
            "<b>%{x}</b><br>" +
            "Rolling Avg: %{y:.1f}<br>" +
            "<extra></extra>"
        )
    )

    fig.update_layout(
        title=f"{team_name} Scoring Trend",
        height=CHART_HEIGHT,

        plot_bgcolor=BACKGROUND_COLOR,
        paper_bgcolor=BACKGROUND_COLOR,

        font=dict(
            color=TEXT_COLOR
        ),

        title_font=dict(
            size=24
        ),

        xaxis=dict(
            title="Date",
            gridcolor=GRID_COLOR
        ),

        yaxis=dict(
            title="Points",
            gridcolor=GRID_COLOR
        ),

        hovermode='x unified',

        legend=dict(
            bgcolor='rgba(0,0,0,0)'
        ),

        margin=dict(l=20, r=20, t=60, b=20)
    )

    return fig

# ─────────────────── PLAYER COMPARISON SCATTER PLOT ───────────────────────────────

def create_player_scatter(df):
    """
    Creates a player comparison scatter plot.

    X-axis = Points per game
    Y-axis = Assists per game
    Bubble size = Rebounds per game

    Used to visually compare player production.
    """

    fig = px.scatter(
        df,
        x='PTS',
        y='AST',
        size='REB',
        color='Team',
        hover_name='Player',
        hover_data={
            'PTS': ':1f',
            'AST': ':1f',
            'REB': ':1f',
            'STL': ':1f',
            'BLK': ':1f',
            'MPG': ':1f',
            'Team': True
        },
        title='NBA Player Production Comparison'
    )

    fig.update_layout(
        height=CHART_HEIGHT,

        plot_bgcolor=BACKGROUND_COLOR,
        paper_bgcolor=BACKGROUND_COLOR,

        font=dict(
            color=TEXT_COLOR
        ),

        title_font=dict(
            size=24
        ),

        xaxis=dict(
            title='Points Per Game',
            gridcolor=GRID_COLOR
        ),

        yaxis=dict(
            title='Assist Per Game',
            gridcolor=GRID_COLOR
        ),

        legend_title='Team',

        margin=dict(l=20, r=20, t=60, b=20)
    )

    fig.update_traces(
        marker=dict(
            opacity=0.75,
            line=dict(width=1)
        )
    )

    return fig

# ─────────────────── PLAYER SHOT CHART ──────────────────────────────────────

def create_shot_chart(df, player_name):
    """
    Creates an NBA shot chart using the NBA's
    recorded shot coordinates.
    """
    made_shots = df[df['made']]
    missed_shots = df[~df['made']]

    fig = go.Figure()

    # Missed shots
    fig.add_trace(
        go.Scatter(
            x=missed_shots['x'],
            y=missed_shots['y'],
            mode='markers',
            name='Missed',

            marker=dict(
                color='red',
                size=7,
                opacity=0.55
            ),

            hovertemplate=
            "<b>Missed Shot</b><br>" +
            "Distance: %{customdata} ft<br>" +
            "<extra></extra",

            customdata=missed_shots['distance']
        )
    )

    # Made shots
    fig.add_trace(
        go.Scatter(
            x=made_shots['x'],
            y=made_shots['y'],
            mode='markers',
            name='Made',

            marker=dict(
                color=LAKERS_GOLD,
                size=8,
                opacity=0.85
            ),

            hovertemplate=
            "<b>Made Shot</b><br>" +
            "Distance: %{customdata} ft<br>" +
            "<extra></extra>",

            customdata=made_shots['distance']
        )
    )

    # ─────────────────── COURT LINES ───────────────────
    court_lines = [

        # Hoop
        dict(
            type="circle",
            x0=-7.5,
            y0=-7.5,
            x1=7.5,
            y1=7.5,
            line=dict(color="white", width=2)
        ),

        # BackBoard
        dict(
            type="line",
            x0=-30,
            y0=-12.5,
            x1=30,
            y1=-12.5,
            line=dict(color="white", width=2)
        ),

        # Paint outer box
        dict(
            type="rect",
            x0=-80,
            y0=-47.5,
            x1=80,
            y1=143,
            line=dict(color="white", width=2)
        ),

        # Paint inner box
        dict(
            type="rect",
            x0=-60,
            y0=-47.5,
            x1=60,
            y1=143,
            line=dict(color="white", width=2)
        ),

        # Free throw circle
        dict(
            type="circle",
            x0=-60,
            y0=83,
            x1=60,
            y1=203,
            line=dict(color="white", width=2)
        ),

        # Left corner three
        dict(
            type="line",
            x0=-220,
            y0=-47.5,
            x1=-220,
            y1=92,
            line=dict(color="white", width=2)
        ),

        # Right corner three
        dict(
            type="line",
            x0=220,
            y0=-47.5,
            x1=220,
            y1=92,
            line=dict(color="white", width=2)
        ),

        # Three point arc
        dict(
            type="path",
            path=(
                "M -220 92 "
                "Q 0 300 220 92"
            ),
            line=dict(color="white", width=2)
        )
    ]

    fig.update_layout(shapes=court_lines)


    fig.update_layout(
        title=f"{player_name} Shot Chart",

        height=700,

        plot_bgcolor=BACKGROUND_COLOR,
        paper_bgcolor=BACKGROUND_COLOR,

        font=dict(
            color=TEXT_COLOR
        ),

        title_font=dict(
            size=24
        ),

        xaxis=dict(
            range=[-250, 250],
            showgrid=False,
            zeroline=False,
            visible=False
        ),

        yaxis=dict(
            range=[-50, 450],
            showgrid=False,
            zeroline=False,
            visible=False,
            scaleanchor="x",
            scaleratio=1
        ),

        legend=dict(
            bgcolor='rgba(0,0,0,0)'
        ),

        margin=dict(l=20, r=20, t=60, b=20)
    )

    return fig

# ─────────────────── GENERIC TABLE STYLING ──────────────────────────────────────

def apply_chart_theme(fig):
    """
    Applies the global dashboard theme
    to any Plotly figure.
    """

    fig.update_layout(
        plot_bgcolor=BACKGROUND_COLOR,
        paper_bgcolor=BACKGROUND_COLOR,
        font=dict(color=TEXT_COLOR)
    )

    return fig