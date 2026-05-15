# NBA Dashboard

A multi-page NBA analytics dashboard built with Streamlit and the `nba_api` library.
Pulls live data from the NBA Stats API and visualizes standings, team trends, player stats,
and shot charts with interactive Plotly charts.

**[Live Demo →](https://danjocorona-nba-dashboard.streamlit.app)**

---

## Features

- **Standings** — West and East conference standings with a horizontal bar chart and sortable table, plus quick league-leader metrics
- **Season Trends** — Game-by-game scoring trend with a 5-game rolling average, stat selector for rebounds/assists/FG%/plus-minus, and a full game log table
- **Player Stats** — Per-game averages for every qualified player (10+ games) with team/PPG filters, sortable table, and a points vs. assists bubble chart
- **Shot Chart** — Every shot attempt plotted on a to-scale NBA court diagram with zone filtering and a zone breakdown table

---

## Tech Stack

| Layer          | Technology                       |
|----------------|----------------------------------|
| Framework      | Streamlit                        |
| Data           | nba_api (NBA Stats API wrapper)  |
| Charts         | Plotly Express + Graph Objects   |
| Data wrangling | Pandas                           |
| Language       | Python 3.10+                     |
| Hosting        | Streamlit Community Cloud        |

---

## Project Structure

```
nba-dashboard/
├── app.py                   # Entry point — page config, sidebar nav, routing
├── views/
│   ├── __init__.py
│   ├── team_overview.py     # Standings page
│   ├── season_trends.py     # Team scoring trends page
│   ├── player_stats.py      # League-wide player stats page
│   └── shot_chart.py        # Player shot chart page
├── utils/
│   ├── __init__.py
│   ├── data.py              # All NBA API calls and data transformations
│   └── charts.py            # All Plotly chart functions
└── requirements.txt
```

### Why this structure?

`utils/data.py` and `utils/charts.py` are completely separate. Data functions fetch
and clean — they never touch Plotly. Chart functions receive clean DataFrames and return
figures — they never touch the API. Views import from both and handle the Streamlit UI layer.
This keeps each layer independently readable and easy to extend.

---

## How It Works

### Caching

Every NBA API call is decorated with `@st.cache_data(ttl=3600)`. The first call hits
the API and stores the result in memory. Every subsequent call within the hour returns
the cached result instantly. This is critical because the NBA API can take 3–10 seconds
per request and will rate-limit you if called too frequently.

### Data Flow

```
User selects team/player in sidebar
  → View calls utils/data.py function with that ID
    → If cached: returns instantly
    → If not cached: hits NBA Stats API, cleans DataFrame, caches result
  → View passes clean DataFrame to utils/charts.py function
    → Returns Plotly figure
  → View renders figure with st.plotly_chart()
```

### Shot Chart Coordinates

The NBA tracks shot location using an (x, y) coordinate system where the center of the
basket is (0, 0). X ranges from -250 to 250 (left to right baseline), Y ranges from
-50 upward toward halfcourt. The court lines in `charts.py` use the same coordinate
system, so shot dots and court lines align automatically. `scaleanchor="x"` with
`scaleratio=1` enforces equal axis scaling so the arc stays circular and court
proportions are correct.

### Rolling Average

`get_team_gamelog()` adds a `PTS_ROLLING` column using `df['PTS'].rolling(window=5).mean()`.
The NBA API returns games newest-first, so the DataFrame is sorted chronologically before
the rolling calculation runs — otherwise the 5-game window would look backward in time.

---

## Running Locally

```bash
# Clone the repo
git clone https://github.com/danjocorona/nba-dashboard
cd nba-dashboard

# Create and activate a virtual environment
python -m venv venv
source venv/bin/activate      # Mac/Linux
venv\Scripts\activate         # Windows

# Install dependencies
pip install -r requirements.txt

# Run
streamlit run app.py
```

The app opens at `http://localhost:8501`.

> **Note:** The NBA API occasionally rate-limits requests. If you see a timeout error,
> wait 30 seconds and reload. Pages that have already loaded are cached for one hour
> and won't re-hit the API.

---

## Deploying to Streamlit Community Cloud

1. Push the repo to GitHub
2. Go to [share.streamlit.io](https://share.streamlit.io) and sign in with GitHub
3. Click **New app**, select your repo, set the main file path to `app.py`
4. Click **Deploy** — Streamlit installs dependencies from `requirements.txt` automatically

No environment variables or secrets needed — the NBA Stats API is public.

---

## License

MIT — open source, fork it and make it your own.