# main.py
import sqlite3
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from contextlib import contextmanager
from pathlib import Path

DB_PATH = Path(__file__).parent.parent / "fantasy_draft.db"

app = FastAPI()

# Allow your FE dev server to hit this without CORS pain
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # tighten later, don't care right now
    allow_methods=["*"],
    allow_headers=["*"],
)

@contextmanager
def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row  # lets you dict(row) each result
    try:
        yield conn
    finally:
        conn.close()

#TODO: no how to support big board via api?
#   graphs

@app.get("/players")
def get_players(position: str | None = None, team_id: int | None = None, available: bool | None = True):
    with get_db() as conn:
        query = """
            SELECT *
            FROM current_year_player_pool players
                LEFT JOIN current_year_draft_results results
                    ON players.player_id = results.player_id
            WHERE 1=1
        """
        params = []

        if (position):
            query += "AND players.player_position = ?"
            params.append(position)

        if (team_id):
            query += "AND results.team_id = ?"
            params.append(team_id)

        if (available):
            query += "AND results.draft_pick_id IS NULL"

        rows = conn.execute(query, params).fetchall()
        return [dict(r) for r in rows]

@app.post("/draft_record")
def record_draft_result(player_id: int, round: int, team_id: int, pick: int):
    with get_db() as conn:
        query = """
            INSERT INTO current_year_draft_results (player_id, round, team_id, pick)
            VALUES (?, ?, ?, ?)
        """
        params = [player_id, round, team_id, pick]
        conn.execute(query, params)
        conn.commit()
        return { "status": "ok" }