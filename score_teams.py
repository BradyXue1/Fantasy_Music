import sqlite3
from scoring_teams_functions import score_teams, total_teams

categories = ['Hot-100', 'Hip-Hop', 'Pop', 'Country', 'Latin']
database="testing.db"
week=1
schedule = [
    [(2,3),(2,4),(3,4)]
    #more to come 
]

conn = sqlite3.connect(database)
cur = conn.cursor()

def score_teams_from_db():
    res = cur.execute("""
        SELECT teams.team_id, teams.team_name, artists.artist_name, artists.artist_genre
        FROM artists 
        LEFT JOIN teams ON artists.team_id = teams.team_id
        LEFT JOIN owners ON teams.owner_id = owners.owner_id
        WHERE teams.team_id != 1
    """)
    teams = {}
    for team_id, team_name, artist_name, genre in res:
        if team_id not in teams:
            teams[team_id] = {cat: {} for cat in categories}
        teams[team_id][genre][artist_name] = 0
    scored_teams = score_teams(teams)
    print(f"Teams: {teams}")
    print(f"Scored Teams: {scored_teams}")
    scores = total_teams(scored_teams)
    return scores

def update_records(scores, matchups):
    for matchup in matchups:
        team_1_id, team_2_id = matchup
        team_1_score = scores.get(team_1_id, 0)
        team_2_score = scores.get(team_2_id, 0)
        if team_1_score > team_2_score:
            winner_id = team_1_id
            cur.execute("UPDATE teams SET team_wins = team_wins + 1 WHERE team_id = ?", (team_1_id,))
            cur.execute("UPDATE teams SET team_losses = team_losses + 1 WHERE team_id = ?", (team_2_id,))
        elif team_2_score > team_1_score:
            winner_id = team_2_id
            cur.execute("UPDATE teams SET team_wins = team_wins + 1 WHERE team_id = ?", (team_2_id,))
            cur.execute("UPDATE teams SET team_losses = team_losses + 1 WHERE team_id = ?", (team_1_id,))
        else:
            winner_id = None
            cur.execute("UPDATE teams SET team_ties = team_ties + 1 WHERE team_id IN (?, ?)", (team_1_id, team_2_id))
        cur.execute("""
            INSERT INTO games (team_1_id, team_2_id, team_1_score, team_2_score, winner_id, week)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (team_1_id, team_2_id, team_1_score, team_2_score, winner_id, week))
        conn.commit()

if __name__ == "__main__":
    scores = score_teams_from_db()
    print(scores)
    update_records(scores, schedule[week-1])
    games=cur.execute("SELECT * FROM games")
    print(games.fetchall())
    teams=cur.execute("SELECT * FROM teams")
    print(teams.fetchall())