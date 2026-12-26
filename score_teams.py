import sqlite3
from scoring_teams_functions import score_teams, total_teams

categories = ['Hot-100', 'Hip-Hop', 'Pop', 'Country', 'Latin']
database="testing.db"
week=1
schedule = [
    [(2,3),(2,4),(3,4)],
    [(2,3),(2,4),(3,4)]
]

conn = sqlite3.connect(database)
cur = conn.cursor()

def insert_artist_scores(scored_teams, week_number):
    chart_map = {
        'Hot-100': 'hot-100',
        'Hip-Hop': 'r-b-hip-hop-songs',
        'Pop': 'pop-songs',
        'Country': 'country-songs',
        'Latin': 'latin-songs',
        'Bench': 'hot-100'
    }
    
    for team_id, genres in scored_teams.items():
        for genre, artists in genres.items():
            for artist_name, score in artists.items():
                cur.execute("SELECT artist_id, artist_genre FROM artists WHERE artist_name = ? AND team_id = ?", 
                           (artist_name, team_id))
                result = cur.fetchone()
                artist_id = result[0]
                current_genre = result[1]
                
                # Store which chart they scored from
                chart = chart_map.get(current_genre, 'hot-100')
                
                cur.execute("""
                    INSERT OR REPLACE INTO artist_scores 
                    (artist_id, week_number, chart, score_points)
                    VALUES (?, ?, ?, ?)
                """, (artist_id, week_number, chart, score))
    conn.commit()

def store_missing_chart_scores(week_number):
    """Store scores for all artists on all charts they appear on"""
    from scoring_functions import score_today
    results = score_today()
    
    chart_mapping = {
        0: 'hot-100',
        1: 'r-b-hip-hop-songs',
        2: 'pop-songs',
        3: 'country-songs',
        4: 'latin-songs'
    }
    
    for chart_index in range(len(categories)):
        chart_scores = results[chart_index]
        
        for row in chart_scores.iter_rows(named=True):
            artist_name = row['artist']
            score = row['score']
            chart = chart_mapping[chart_index]
            
            cur.execute("SELECT artist_id FROM artists WHERE artist_name = ?", (artist_name,))
            result = cur.fetchone()
            
            if result:
                artist_id = result[0]
                cur.execute("""
                    INSERT OR IGNORE INTO artist_scores 
                    (artist_id, week_number, chart, score_points)
                    VALUES (?, ?, ?, ?)
                """, (artist_id, week_number, chart, score))
    
    conn.commit()

def score_teams_from_db(week_number):
    res = cur.execute("""
        SELECT DISTINCT teams.team_id, teams.team_name, artists.artist_name, artists.artist_genre
        FROM artists 
        LEFT JOIN teams ON artists.team_id = teams.team_id
    """)
    teams = {}
    for team_id, team_name, artist_name, genre in res:
        if team_id not in teams:
            teams[team_id] = {cat: {} for cat in categories}
        scoring_genre = "Hot-100" if (genre == "Bench" or genre is None) else genre
        teams[team_id][scoring_genre][artist_name] = 0
    scored_teams = score_teams(teams)
    insert_artist_scores(scored_teams, week_number)
    store_missing_chart_scores(week_number)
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
    scores = score_teams_from_db(week)
    print(scores)
    update_records(scores, schedule[week-1])
    games=cur.execute("SELECT * FROM games")
    print(games.fetchall())
    teams=cur.execute("SELECT * FROM teams")
    print(teams.fetchall())
    scores=cur.execute("SELECT * FROM artist_scores")
    print(scores.fetchall())