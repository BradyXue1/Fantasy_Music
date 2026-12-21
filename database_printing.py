import sqlite3

conn = sqlite3.connect('testing.db')
cur = conn.cursor()

res = cur.execute("""
    SELECT artist_name, artist_genre
    FROM artists 
    LEFT JOIN teams ON artists.team_id = teams.team_id
    LEFT JOIN owners ON teams.owner_id = owners.owner_id
    WHERE owners.owner_name = 'Bentley'

""")

print(res.fetchall())