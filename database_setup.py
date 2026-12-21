import sqlite3
import polars as pl

conn = sqlite3.connect('testing.db')
cur = conn.cursor()

cur.execute("CREATE TABLE teams(team_id, owner_id, team_name, artist1_id, " \
"artist2_id, artist3_id, artist4_id, artist5_id, artist6_id, artist7_id, artist8_id, artist9_id, " \
"artist10_id", "artist11_id, artist12_id, artist13_id, artist14_id, artist15_id, artist16_id,)")

cur.execute("CREATE TABLE players(player_id, player_name, player_wins, player_losses, player_total_points,)")