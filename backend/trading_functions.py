import sqlite3
from datetime import date
import json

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
        type1 = "Waiver Drop"
        type2 = "Waiver Pickup"
    else:
        type1 = "Trade"
        type2 = "Trade"    
    today=date.today()
    if waiver:
        cur.execute(f'''
            UPDATE artists
            SET team_id = ?, artist_genre = null
            WHERE artist_id IN ({placeholders_1})
        ''', [team_2_id] + list(team_1_artist_ids))
    else:    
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
    all_traded_artists = team_1_artist_ids + team_2_artist_ids
    
    for artist_id in all_traded_artists:
        # Get all weeks this artist has scores for
        cur.execute("""
            SELECT DISTINCT week_number FROM artist_scores
            WHERE artist_id = ?
        """, (artist_id,))
        
        weeks = [row[0] for row in cur.fetchall()]
        
        for week in weeks:
            # Get hot-100 score for this week
            cur.execute("""
                SELECT score_points FROM artist_scores
                WHERE artist_id = ? AND week_number = ? AND chart = 'hot-100'
            """, (artist_id, week))
            
            score_row = cur.fetchone()
            hot100_score = score_row[0] if score_row else 0
            
            # Update their score to use hot-100
            cur.execute("""
                INSERT OR REPLACE INTO artist_scores (artist_id, week_number, chart, score_points)
                VALUES (?, ?, 'hot-100', ?)
            """, (artist_id, week, hot100_score))
            
    conn.commit()
    return True, "Trade Successful!"

def propose_trade(conn, team_1_id, team_2_id, team_1_artist_ids, team_2_artist_ids, waiver):
    cur = conn.cursor()
    
    # Validate both teams own their artists
    placeholders_1 = ','.join('?' * len(team_1_artist_ids))
    cur.execute(f'''
        SELECT COUNT(*) FROM artists
        WHERE artist_id IN ({placeholders_1})
        AND team_id = ?
    ''', list(team_1_artist_ids) + [team_1_id])
    if cur.fetchone()[0] != len(team_1_artist_ids):
        return False, "Team 1 doesn't own all those artists"
    
    placeholders_2 = ','.join('?' * len(team_2_artist_ids))
    cur.execute(f'''
        SELECT COUNT(*) FROM artists
        WHERE artist_id IN ({placeholders_2})
        AND team_id = ?
    ''', list(team_2_artist_ids) + [team_2_id])
    if cur.fetchone()[0] != len(team_2_artist_ids):
        return False, "Team 2 doesn't own all those artists"
    
    # Create trade request
    today = date.today().isoformat()
    cur.execute('''
        INSERT INTO trade_requests 
        (team_1_id, team_2_id, team_1_artist_ids, team_2_artist_ids, waiver, created_date, status)
        VALUES (?, ?, ?, ?, ?, ?, 'pending')
    ''', (team_1_id, team_2_id, json.dumps(team_1_artist_ids), json.dumps(team_2_artist_ids), 
          int(waiver), today))
    
    conn.commit()
    trade_request_id = cur.lastrowid
    return True, f"Trade request {trade_request_id} created"

def accept_trade(conn, trade_request_id):
    cur = conn.cursor()
    
    # Get trade request
    cur.execute('''
        SELECT team_1_id, team_2_id, team_1_artist_ids, team_2_artist_ids, waiver, status
        FROM trade_requests
        WHERE trade_request_id = ?
    ''', (trade_request_id,))
    
    result = cur.fetchone()
    if not result:
        return False, "Trade request not found"
    
    team_1_id, team_2_id, artist_ids_1_json, artist_ids_2_json, waiver, status = result
    
    if status != 'pending':
        return False, f"Trade request is already {status}"
    
    team_1_artist_ids = json.loads(artist_ids_1_json)
    team_2_artist_ids = json.loads(artist_ids_2_json)
    
    # Execute the actual trade
    success, message = trade(conn, team_1_id, team_2_id, team_1_artist_ids, team_2_artist_ids, bool(waiver))
    
    if success:
        # Update trade request status
        today = date.today().isoformat()
        cur.execute('''
            UPDATE trade_requests
            SET status = 'accepted', decision_date = ?
            WHERE trade_request_id = ?
        ''', (today, trade_request_id))
        conn.commit()
    
    return success, message

def reject_trade(conn, trade_request_id, rejection_reason: str = None):
    cur = conn.cursor()
    
    cur.execute('''
        SELECT status FROM trade_requests WHERE trade_request_id = ?
    ''', (trade_request_id,))
    
    result = cur.fetchone()
    if not result:
        return False, "Trade request not found"
    
    if result[0] != 'pending':
        return False, f"Trade request is already {result[0]}"
    
    today = date.today().isoformat()
    cur.execute('''
        UPDATE trade_requests
        SET status = 'rejected', decision_date = ?, rejection_reason = ?
        WHERE trade_request_id = ?
    ''', (today, rejection_reason, trade_request_id))
    
    conn.commit()
    return True, "Trade request rejected"

def switch_artist_genre(conn,artist_id, new_genre):
    cur=conn.cursor()
    """Switch an artist's genre and update their scores for all weeks"""
    chart_map = {
        'Hot-100': 'hot-100',
        'Hip-Hop': 'r-b-hip-hop-songs',
        'Pop': 'pop-songs',
        'Country': 'country-songs',
        'Latin': 'latin-songs',
        'Bench': 'hot-100'
    }
    
    cur.execute("UPDATE artists SET artist_genre = ? WHERE artist_id = ?", (new_genre, artist_id))
    
    new_chart = chart_map.get(new_genre, 'hot-100')
    
    # Get all weeks and update
    cur.execute("SELECT DISTINCT week_number FROM artist_scores WHERE artist_id = ?", (artist_id,))
    weeks = [row[0] for row in cur.fetchall()]
    
    for week in weeks:
        cur.execute("""
            SELECT score_points FROM artist_scores
            WHERE artist_id = ? AND week_number = ? AND chart = ?
        """, (artist_id, week, new_chart))
        
        score_row = cur.fetchone()
        new_score = score_row[0] if score_row else 0
        
        cur.execute("""
            INSERT OR REPLACE INTO artist_scores (artist_id, week_number, chart, score_points)
            VALUES (?, ?, ?, ?)
        """, (artist_id, week, new_chart, new_score))
    
    conn.commit()
    return True, f"Artist switched to {new_genre}"

if __name__ == "__main__":
    conn=sqlite3.connect('testing.db', check_same_thread=False)
    trade(conn, 2, 3, [6], [14], False)
    switch_artist_genre(conn, 6, "Country")