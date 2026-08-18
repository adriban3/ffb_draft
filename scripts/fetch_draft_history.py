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

        current_year_draft = league.draft

        player_info_list = league.player_info(playerId=[draft.playerId for draft in current_year_draft])

        position_by_player_id = {player.playerId: player.position for player in player_info_list}

        # how do I handle the map from draft.playerId to player_info position
        formatted_draft = [(year, draft.team.team_id, position_by_player_id.get(draft.playerId), draft.round_num, draft.round_pick, draft.playerName) for draft in current_year_draft]

        connection.executemany(
            "INSERT INTO draft_history (year, team_id, player_position, round, pick, player_name) VALUES (?, ?, ?, ?, ?, ?)",
            formatted_draft
        )

        connection.commit()
finally:
    connection.close()