import sqlite3

conn = sqlite3.connect('testing.db')
cur = conn.cursor()

def trade(team_1_id, team_2_id, team_1_artist_ids, team_2_artist_ids):
    #team_1_artist_ids are the artists that are CURRENTLY ON TEAM 1 that will GO TO TEAM 2
    placeholders_1 = ','.join('?' * len(team_1_artist_ids))
    cur.execute(f'''
        SELECT COUNT(*) FROM artists
        WHERE artist_id IN ({placeholders_1})
        AND team_id = ?
    ''', list(team_1_artist_ids) + [team_1_id])
    if cur.fetchone()[0] != len(team_1_artist_ids):
        print("Error: Team 1 doesn't own all those artists")
        return False
    # Validate team_2 owns all team_2_artist_ids
    placeholders_2 = ','.join('?' * len(team_2_artist_ids))
    cur.execute(f'''
        SELECT COUNT(*) FROM artists
        WHERE artist_id IN ({placeholders_2})
        AND team_id = ?
    ''', list(team_2_artist_ids) + [team_2_id])
    if cur.fetchone()[0] != len(team_2_artist_ids):
        print("Error: Team 2 doesn't own all those artists")
        return False
    
    cur.execute(f'''
        UPDATE artists
        SET team_id = ?, artist_genre = "Bench"
        WHERE artist_id IN ({placeholders_1})
    ''', [team_2_id] + list(team_1_artist_ids))
    cur.execute(f'''
        UPDATE artists
        SET team_id = ?, artist_genre = "Bench"
        WHERE artist_id IN ({placeholders_2})
    ''', [team_1_id] + list(team_2_artist_ids))

    conn.commit()

if __name__ == "__main__":
    #trade(2,3,[5],[11,14])
    trade(3,2,[5],[11,14])
    team_2=cur.execute("SELECT * FROM artists WHERE team_id = 2")
    print(team_2.fetchall())
    team_3=cur.execute("SELECT * FROM artists WHERE team_id = 3")
    print(team_3.fetchall())