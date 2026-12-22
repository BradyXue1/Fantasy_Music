import sqlite3
from score_teams import score_teams, total_teams_print

categories = ['Hot-100', 'Hip-Hop', 'Pop', 'Country', 'Latin']

conn = sqlite3.connect('testing.db')
cur = conn.cursor()

res = cur.execute("""
    SELECT teams.team_id, teams.team_name, artists.artist_name, artists.artist_genre
    FROM artists 
    LEFT JOIN teams ON artists.team_id = teams.team_id
    LEFT JOIN owners ON teams.owner_id = owners.owner_id
""")

teams = {}
for team_id, team_name, artist_name, genre in res:
    if team_name not in teams:
        teams[team_name] = {cat: {} for cat in categories}
    teams[team_name][genre][artist_name] = 0

# Now pass to scoring
scored_teams = score_teams(teams)

print(f"Teams: {teams}")
print(f"Scored Teams: {scored_teams}")
total_teams_print(scored_teams)