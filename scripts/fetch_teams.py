from espn_api.football import League
from dotenv import load_dotenv
import os
from constants.POSITION_MAP import POSITION_MAP
from db import schema

load_dotenv()

connection = schema.get_connection()

for year in range(2026, 2013, -1):
    league = League(
        league_id=int(os.environ["LEAGUE_ID"]),
        year=year,
        espn_s2=os.environ["ESPN_S2"],
        swid=os.environ["SWID"]
    )

    current_year_teams = league.teams

    formatted_teams = [(team.team_name, team.owners[0].firstname, team.owners[0].lastname) for team in current_year_teams]

    try:
        if (year == 2026):
            connection.executemany(
                "INSERT INTO teams (owner_name, team_name) VALUES (?, ?))"
            )

        connection.executemany(
            "INSERT INTO team_map (team_map_name, owner_first_name, owner_last_name) VALUES (?, ?, ?)",
            formatted_teams
        )

        connection.commit()
    finally:
        connection.close()