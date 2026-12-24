import sqlite3

conn = sqlite3.connect('testing.db')
cur = conn.cursor()

def trade(team_1_id, team_2_id, team_1_artist_ids, team_2_artist_ids):
    #team_1_artist_ids are the artists that are CURRENTLY ON TEAM 1 that will GO TO TEAM 2
    placeholders_1 = ','.join('?' * len(team_1_artist_ids))
    placeholders_2 = ','.join('?' * len(team_2_artist_ids))
    cur.execute('''
        UPDATE artists
        SET team_id = ?
        WHERE artist_id IN ({placeholders_1})
    ''', [team_2_id] + list(team_1_artist_ids))
    cur.execute('''
        UPDATE artists
        SET team_id = ?
        WHERE artist_id IN ({placeholders_2})
    ''', [team_1_id] + list(team_2_artist_ids))
    
    cur.commit()

if __name__ == "__main__":
    trade(2,3,[5],[11,14])
    artists=cur.execute("SELECT * FROM artists WHERE team_id IN (2,3)")
    print(artists.fetchall())