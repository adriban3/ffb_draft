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
    for position, position_id in POSITION_MAP.items():
        current_player_pool_batch = league.free_agents(position=position, size=1000)

        if not current_player_pool_batch:
            continue

        formatted_batch = [(player.name, position) for player in current_player_pool_batch]

        connection.executemany(
            "INSERT INTO current_year_player_pool (player_name, player_position) VALUES (?, ?)",
            formatted_batch
        )

        connection.commit()
finally:
    connection.close()