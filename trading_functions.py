import sqlite3
from datetime import date

def trade(conn, team_1_id, team_2_id, team_1_artist_ids, team_2_artist_ids, waiver):
    cur=conn.cursor()
    #team_1_artist_ids are the artists that are CURRENTLY ON TEAM 1 that will GO TO TEAM 2
    placeholders_1 = ','.join('?' * len(team_1_artist_ids))
    cur.execute(f'''
        SELECT COUNT(*) FROM artists
        WHERE artist_id IN ({placeholders_1})
        AND team_id = ?
    ''', list(team_1_artist_ids) + [team_1_id])
    if cur.fetchone()[0] != len(team_1_artist_ids):
        print("Error: Team 1 doesn't own all those artists")
        return False, "Error: Team 1 doesn't own all those artists"
    # Validate team_2 owns all team_2_artist_ids
    placeholders_2 = ','.join('?' * len(team_2_artist_ids))
    cur.execute(f'''
        SELECT COUNT(*) FROM artists
        WHERE artist_id IN ({placeholders_2})
        AND team_id = ?
    ''', list(team_2_artist_ids) + [team_2_id])
    if cur.fetchone()[0] != len(team_2_artist_ids):
        print("Error: Team 2 doesn't own all those artists")
        return False, "Error: Team 2 doesn't own all those artists"

    #So if this is a waiver wire pickup, team ONE will be the waiver team, team 2 is the human
    if waiver:
        type1 = "Waiver Pickup"
        type2 = "Drop"
    else:
        type1 = "Trade"
        type2 = "Trade"    
    today=date.today()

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
    
    for i in team_1_artist_ids:
        cur.execute(f'''
            INSERT INTO transactions (artist_id, from_team_id, to_team_id, transaction_type, transaction_date) 
            VALUES (?,?,?,?,?)
        ''', (i, team_1_id, team_2_id, type1, today))
    for j in team_2_artist_ids:
            cur.execute(f'''
                INSERT INTO transactions (artist_id, from_team_id, to_team_id, transaction_type, transaction_date) 
                VALUES (?,?,?,?,?)
            ''', (j, team_2_id, team_1_id, type2, today))
    conn.commit()
    return True, "Trade Successful!"

if __name__ == "__main__":
    trade(2,3,[5],[11,14], False)
    #trade(3,2,[5],[11,14], False)
    #team_2=cur.execute("SELECT * FROM artists WHERE team_id = 2")
    #print(team_2.fetchall())
    #team_3=cur.execute("SELECT * FROM artists WHERE team_id = 3")
    #print(team_3.fetchall())
    #transactions=cur.execute("SELECT * FROM transactions")
    #print(transactions.fetchall())