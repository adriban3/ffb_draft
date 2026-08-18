from espn_api.football import League
from dotenv import load_dotenv
import os
from constants.POSITION_MAP import POSITION_MAP
from db import schema

load_dotenv()

league = League(
    league_id=int(os.environ["LEAGUE_ID"]),
    year=2026,
    espn_s2=os.environ["ESPN_S2"],
    swid=os.environ["SWID"]
)

connection = schema.get_connection()

try:
    current_year_teams = league.teams

    formatted_teams = [(team.owners[0]['firstName'] + team.owners[0]['lastName'], team.team_name, team.team_id) for team in current_year_teams]

    connection.executemany(
        "INSERT INTO teams (owner_name, team_name, team_external_id) VALUES (?, ?, ?)",
        formatted_teams
    )

    connection.commit()
finally:
    connection.close()