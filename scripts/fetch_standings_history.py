from espn_api.football import League
from dotenv import load_dotenv
import os
from constants.POSITION_MAP import POSITION_MAP
from db import schema

load_dotenv()

connection = schema.get_connection()

try:
    for year in range(2014, 2026, 1):
        league = League(
            league_id=int(os.environ["LEAGUE_ID"]),
            year=year,
            espn_s2=os.environ["ESPN_S2"],
            swid=os.environ["SWID"]
        )

        current_year_standings = league.standings()

        # plus one cuz 0 based indexing throws things off
        formatted_standings = [(standing.team_id, index+1, year) for index, standing in enumerate(current_year_standings)]

        connection.executemany(
            "INSERT INTO standings_history (team_id, standings_position, year) VALUES (?, ?, ?)",
            formatted_standings
        )

        connection.commit()
finally:
    connection.close()