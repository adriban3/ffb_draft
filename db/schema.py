import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).parent.parent / "fantasy_draft.db"

SCHEMA = """
CREATE TABLE IF NOT EXISTS teams (
    team_id INTEGER PRIMARY KEY,
    owner_name TEXT,
    team_name TEXT,
    current_year_draft_position INTEGER,
    team_external_id TEXT
);

CREATE TABLE IF NOT EXISTS current_year_player_pool (
    player_id INTEGER PRIMARY KEY,
    player_name TEXT,
    player_image_url TEXT,
    player_position TEXT,
    player_metadata TEXT
);

CREATE TABLE IF NOT EXISTS current_year_draft_results (
    draft_pick_id INTEGER PRIMARY KEY,
    player_id INTEGER REFERENCES current_year_player_pool(player_id),
    round INTEGER,
    team_id INTEGER REFERENCES teams(team_id),
    pick INTEGER
);

CREATE TABLE IF NOT EXISTS draft_history (
    draft_pick_id INTEGER PRIMARY KEY,
    year INTEGER,
    team_id INTEGER REFERENCES teams(team_id),
    player_position TEXT,
    round INTEGER,
    pick INTEGER,
    player_name TEXT
);

CREATE TABLE IF NOT EXISTS standings_history (
    standing_id INTEGER PRIMARY KEY,
    team_id INTEGER REFERENCES teams(team_id),
    standings_position INTEGER,
    year INTEGER
)
"""

def get_connection() -> sqlite3.Connection:
    """Returns a connection to the db, creating the file if not exists."""
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreigh_keys = ON")
    return conn

def init_db() -> None:
    """Creates all tables if they don't already exist."""
    conn = get_connection()
    conn.executescript(SCHEMA)
    conn.commit()
    
if __name__ == "__main__":
    init_db()
    print(f"Databasea initialized at {DB_PATH}")