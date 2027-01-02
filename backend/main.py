from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List
import sqlite3
from trading_functions import propose_a_trade, accept_a_trade, reject_a_trade, trade, switch_artist_genre
import os
import json
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
conn = sqlite3.connect('testing.db', check_same_thread=False)
cur = conn.cursor()

class TradeRequest(BaseModel):
    team_1_id: int
    team_2_id: int
    team_1_artist_names: list[str]
    team_2_artist_names: list[str]
    waiver: bool = False

class TradeRequestCreate(BaseModel):
    proposing_team_id: int
    receiving_team_id: int
    proposing_artist_ids: List[int]
    receiving_artist_ids: List[int]
    waiver: bool = False

class TradeRequestResponse(BaseModel):
    trade_request_id: int
    team_1_id: int
    team_2_id: int
    team_1_artist_ids: List[int]
    team_2_artist_ids: List[int]
    waiver: bool
    status: str
    created_date: str

class WaiverClaimCreate(BaseModel):
    team_id: int
    claim_artist_ids: List[int]  # Free agent to claim
    drop_artist_ids: List[int] = []  # Artist to drop

def get_artist_ids(conn, team_id, artist_names):
    cur = conn.cursor()

    if not artist_names:
        return []

    artist_ids = []

    for name in artist_names:
        cur.execute("""
            SELECT artist_id
            FROM artists
            WHERE team_id = ?
            AND LOWER(artist_name) = LOWER(?)
        """, (team_id, name.strip()))

        results = cur.fetchall()

        if len(results) != 1:
            return None

        artist_ids.append(results[0][0])

    if len(set(artist_ids)) != len(artist_ids):
        return None

    return artist_ids

@app.get("/teams")
def get_all_teams():
    cur.execute('''
        SELECT t.team_id, t.team_name, t.owner_id, o.owner_name, t.team_wins, t.team_losses, t.team_ties
        FROM teams t
        LEFT JOIN owners o ON t.owner_id = o.owner_id
        WHERE team_id != 1
        ORDER BY t.team_wins DESC
    ''')
    teams = [{"team_id": row[0], "team_name": row[1], "owner_id": row[2], "owner_name": row[3],
              "wins": row[4], "losses": row[5], "ties": row[6]} 
             for row in cur.fetchall()]
    return {"teams": teams}

@app.get("/teams/{team_id}")
def get_team(team_id: int, week: int = None):
    try:
        cur.execute("""SELECT t.team_name, o.owner_name, t.team_wins, t.team_losses, t.team_ties
                    FROM teams t 
                    LEFT JOIN owners o ON t.owner_id = o.owner_id
                    WHERE team_id = ?""", [team_id])
        team_name, owner_name, team_wins, team_losses, team_ties = cur.fetchone()
        # Get artists with total score and current week score
        cur.execute("""
            SELECT a.artist_id, a.artist_name, a.artist_genre, 
                COALESCE(SUM(s.score_points), 0) as total_score,
                COALESCE(SUM(CASE WHEN s.week_number = ? THEN s.score_points ELSE 0 END), 0) as week_score
            FROM artists a
            LEFT JOIN artist_scores s ON a.artist_id = s.artist_id AND s.chart = CASE COALESCE(a.artist_genre, 'Hot-100')
                WHEN 'Hot-100' THEN 'hot-100'
                WHEN 'Hip-Hop' THEN 'r-b-hip-hop-songs'
                WHEN 'Pop' THEN 'pop-songs'
                WHEN 'Country' THEN 'country-songs'
                WHEN 'Latin' THEN 'latin-songs'
                WHEN 'Bench' THEN 'hot-100'
            END
            WHERE a.team_id = ?
            GROUP BY a.artist_id
             ORDER BY 
              CASE a.artist_genre
                WHEN 'Hot-100' THEN 1
                WHEN 'Hip-Hop' THEN 2
                WHEN 'Pop' THEN 3
                WHEN 'Country' THEN 4
                WHEN 'Latin' THEN 5
                WHEN 'Bench' THEN 6
                ELSE 999
              END,
              total_score DESC
        """, [week, team_id])
        artists = [{"artist_id": row[0], "artist_name": row[1], 
                   "genre": row[2], "total_score": row[3], "week_score": row[4]} 
                   for row in cur.fetchall()]
        return {
            "team_id": team_id,
            "team_name": team_name,
            "owner_name": owner_name,
            "team_wins": team_wins,
            "team_losses": team_losses,
            "team_ties": team_ties,
            "week": week,
            "artists": artists
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/teams/{team_id}/transactions")
def get_team_transaction_history(team_id: int):
    try:
        cur.execute("""
            SELECT t.artist_id, 
                a.artist_name,
                t.from_team_id, 
                tf.team_name as from_team_name,
                t.to_team_id, 
                tt.team_name as to_team_name,
                t.transaction_type, 
                t.transaction_date
            FROM transactions t
            LEFT JOIN teams tf ON t.from_team_id = tf.team_id
            LEFT JOIN teams tt ON t.to_team_id = tt.team_id
            LEFT JOIN artists a ON t.artist_id = a.artist_id
            WHERE t.from_team_id = ? OR t.to_team_id = ?
        """, (team_id, team_id))
        transactions = [{
            "artist_id": row[0], "artist_name": row[1], "from_team_id": row[2], "from_team_name": row[3],
            "to_team_id": row[4], "to_team_name": row[5], "transaction_type": row[6], "transaction_date": row[7]
        } for row in cur.fetchall()]
        return transactions
    except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))

@app.get("/teams/{team_id}/trade_requests")
def get_pending_trades(team_id: int):
    """Get all pending trades for a team (ones they need to respond to)"""
    try:
        cur.execute('''
            SELECT r.trade_request_id, r.team_1_id, t1.team_name, 
                   r.team_2_id, t2.team_name, 
                   r.team_1_artist_ids, r.team_2_artist_ids, r.created_date
            FROM trade_requests r
            JOIN teams t1 ON r.team_1_id = t1.team_id
            JOIN teams t2 ON r.team_2_id = t2.team_id
            WHERE r.team_2_id = ? AND r.status = 'pending'
            ORDER BY r.created_date DESC
        ''', (team_id,))
        
        trades = []
        for row in cur.fetchall():
            team_1_ids = json.loads(row[5])
            team_2_ids = json.loads(row[6])
            
            # Get artist names
            cur.execute('SELECT artist_id, artist_name FROM artists WHERE artist_id IN ({})'.format(
                ','.join('?' * len(team_1_ids + team_2_ids))
            ), team_1_ids + team_2_ids)
            
            artist_map = {r[0]: r[1] for r in cur.fetchall()}
            
            trades.append({
                "trade_request_id": row[0],
                "team_1_id": row[1],
                "team_1_name": row[2],
                "team_2_id": row[3],
                "team_2_name": row[4],
                "team_1_artists": [{"id": aid, "name": artist_map.get(aid)} for aid in team_1_ids],
                "team_2_artists": [{"id": aid, "name": artist_map.get(aid)} for aid in team_2_ids],
                "created_date": row[7]
            })
        
        return {"team_id": team_id, "pending_trades": trades}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/artists/{artist_name}")
def get_artist(artist_name: str):
    try:
        print(f"DEBUG: Searching for artist: '{artist_name}'")
        cur.execute("""
            SELECT a.artist_id, a.artist_name, a.team_id, t.team_name,
                a.artist_genre, s.week_number,
                MAX(CASE WHEN s.chart = 'hot-100' THEN s.score_points END) as hot_100_score,
                MAX(CASE WHEN s.chart = 'pop-songs' THEN s.score_points END) as pop_score,
                MAX(CASE WHEN s.chart = 'country-songs' THEN s.score_points END) as country_score,
                MAX(CASE WHEN s.chart = 'r-b-hip-hop-songs' THEN s.score_points END) as hiphop_score,
                MAX(CASE WHEN s.chart = 'latin-songs' THEN s.score_points END) as latin_score
            FROM artists a
            LEFT JOIN artist_scores s ON a.artist_id = s.artist_id
            LEFT JOIN teams t ON a.team_id = t.team_id
            WHERE LOWER(a.artist_name) = LOWER(?)
            GROUP BY a.artist_id, a.artist_name, a.team_id,
                     t.team_name, a.artist_genre, s.week_number
            ORDER BY s.week_number DESC
        """, [artist_name])

        rows = cur.fetchall()

        if not rows:
            raise HTTPException(status_code=404, detail="Artist not found")

        artist = {
            "artist_id": rows[0][0],
            "artist_name": rows[0][1],
            "current_team": {
                "team_id": rows[0][2],
                "team_name": rows[0][3]
            },
            "current_genre": rows[0][4],
            "weeks": [
                {
                    "week": row[5],
                    "hot_100_score": row[6],
                    "pop_score": row[7],
                    "country_score": row[8],
                    "hiphop_score": row[9],
                    "latin_score": row[10]
                }
                for row in rows if row[5] is not None
            ]
        }
        return artist
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/artists/{artist_id}/change_genre")
def change_artist_genre(artist_id: int, new_genre: str):
    if new_genre not in {
        "Hot-100",
        "Hip-Hop",
        "Pop",
        "Country",
        "Latin",
        "Bench",
    }: raise HTTPException(status_code=400, detail="Invalid genre, enter Hot-100, Hip-Hop, Pop, Country, Latin, or Bench")
        
    success, message = switch_artist_genre(conn, artist_id, new_genre)
    if not success:
        raise HTTPException(status_code=400, detail=message)
    return {"status": "success", "message": message}

@app.get("/games/{week_id}")
def get_games(week_id: int):
    try:
        cur.execute("""
            SELECT g.team_1_id, t1.team_name, g.team_2_id, t2.team_name, g.winner_id, tw.team_name, g.week 
            FROM games g
            LEFT JOIN teams t1 ON g.team_1_id = t1.team_id
            LEFT JOIN teams t2 ON g.team_2_id = t2.team_id 
            LEFT JOIN teams tw ON g.winner_id = tw.team_id
            WHERE g.week = ?
        """, [week_id])
        games = [{
            "team_1_id": row[0], "team_1_name": row[1], "team_2_id": row[2], "team_2_name": row[3],
            "winner_id": row[4], "winner_name": row[5], "week": row[6]
        } for row in cur.fetchall()]
        return games
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    
@app.get("/games/{week_id}/{team_id}")
def get_games_by_team(week_id: int, team_id: int):
    try:
        cur.execute("""
            SELECT g.team_1_id, t1.team_name, g.team_2_id, t2.team_name, g.winner_id, tw.team_name, g.week 
            FROM games g
            LEFT JOIN teams t1 ON g.team_1_id = t1.team_id
            LEFT JOIN teams t2 ON g.team_2_id = t2.team_id 
            LEFT JOIN teams tw ON g.winner_id = tw.team_id
            WHERE g.week = ? AND (g.team_1_id = ? OR g.team_2_id = ?)
        """, [week_id, team_id, team_id])
        games = [{
            "team_1_id": row[0], "team_1_name": row[1], "team_2_id": row[2], "team_2_name": row[3],
            "winner_id": row[4], "winner_name": row[5], "week": row[6]
        } for row in cur.fetchall()]
        return games
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/standings")
def get_standings():
    try:
        cur.execute("""
            SELECT t.team_id, t.team_name, t.team_wins, t.team_losses, t.team_ties
            FROM teams t
            WHERE t.team_id != 1
            ORDER BY t.team_wins DESC
        """)
        standings = [{
            "team_id": row[0], "team_name": row[1], "wins": row[2], "losses": row[3], "ties": row[4]
        } for row in cur.fetchall()]
        return standings
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/leaderboard")
def get_leaderboard(week: int = 1):
    try:
        cur.execute("""
            SELECT s.artist_id, a.artist_name, s.week_number, s.chart, s.score_points
            FROM artist_scores s
            LEFT JOIN artists a ON s.artist_id = a.artist_id
            WHERE s.week_number = ?
            ORDER BY s.score_points DESC
            LIMIT 10
        """, [week])
        scores = [{
            "artist_id": row[0], "artist_name": row[1], "week": row[2], "genre": row[3], "score": row[4]
        } for row in cur.fetchall()]
        return scores
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/leaderboard/{genre}")
def get_leaderboard_by_genre(week: int = 1, genre: str = "Hot-100"):
    if genre not in {
            "All",
            "Hot-100",
            "Hip-Hop",
            "Pop",
            "Country",
            "Latin",
            "Bench",
        }: raise HTTPException(status_code=400, detail="Invalid genre, enter Hot-100, Hip-Hop, Pop, Country, Latin, or Bench")
    chart_map = {
        'Hot-100': 'hot-100',
        'Hip-Hop': 'r-b-hip-hop-songs',
        'Pop': 'pop-songs',
        'Country': 'country-songs',
        'Latin': 'latin-songs',
        'Bench': 'hot-100'
    }
    chart = chart_map.get(genre)
    if genre == "All":
        return get_leaderboard(week)
    try:
        cur.execute("""
            SELECT s.artist_id, a.artist_name, s.week_number, s.chart, s.score_points
            FROM artist_scores s
            LEFT JOIN artists a ON s.artist_id = a.artist_id
            WHERE s.week_number = ?
            AND s.chart = ?
            ORDER BY s.score_points DESC
            LIMIT 10
        """, [week, chart])
        scores = [{
            "artist_id": row[0], "artist_name": row[1], "week": row[2], "genre": row[3], "score": row[4]
        } for row in cur.fetchall()]
        return scores
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/waivers")
def get_waiver_wire_artists(genre: str = 'Hot-100', week: int = 1):
    try:
        # Map genre to chart name
        chart_map = {
            'Hot-100': 'hot-100',
            'Hip-Hop': 'r-b-hip-hop-songs',
            'Pop': 'pop-songs',
            'Country': 'country-songs',
            'Latin': 'latin-songs',
            'Bench': 'hot-100'
        }
        chart = chart_map.get(genre, 'hot-100')
        
        cur.execute("""
             SELECT a.artist_id, a.artist_name, 
                COALESCE(SUM(s.score_points), 0) as total_score,
                COALESCE(SUM(CASE WHEN s.week_number = ? THEN s.score_points ELSE 0 END), 0) as week_score
            FROM artists a
            LEFT JOIN artist_scores s ON a.artist_id = s.artist_id AND s.chart = ?
            WHERE a.team_id = 1
            GROUP BY a.artist_id
            ORDER BY total_score DESC
        """, [week, chart])
        artists = [{"artist_id": row[0], "artist_name": row[1], "total_score": row[2], "week_score": row[3]
                    } for row in cur.fetchall()]
        return artists
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/waivers/claim")
def claim(claim: WaiverClaimCreate):
    try:
        # Validate artist is free agent, team owns drop_artist_id
        placeholders = ','.join('?' * len(claim.drop_artist_ids))
        cur.execute(f'''
                SELECT COUNT(*) FROM artists
                WHERE artist_id IN ({placeholders})
                AND team_id = ?
            ''', list(claim.drop_artist_ids) + [claim.team_id])
        if cur.fetchone()[0] != len(claim.drop_artist_ids):
            print("Error: Team doesn't own all those artists")
            return False, "Error: Team doesn't own all those artists"
        placeholders = ','.join('?' * len(claim.claim_artist_ids))
        cur.execute(f'''
            SELECT COUNT(*) FROM artists
            WHERE artist_id IN ({placeholders})
            AND team_id = ?
        ''', list(claim.claim_artist_ids) + [1])
        if cur.fetchone()[0] != len(claim.claim_artist_ids):
            print("Error: Those artists aren't all available on the waiver wire")
            return False, "Error: Those artists aren't all available on the waiver wire"
        # Execute immediately without proposal
        success, message = trade(
            conn,
            claim.team_id,  # team claiming
            1,  # no other team
            claim.drop_artist_ids,
            claim.claim_artist_ids,
            waiver=True
        )
        if not success:
            raise HTTPException(status_code=400, detail=message)
        
        return {
            "status": "success",
            "team_id": claim.team_id,
            "claimed_artists": claim.claim_artist_ids,
            "dropped_artists": claim.drop_artist_ids
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/trades/propose")
def create_trade_request(data: TradeRequest):
    try:
        team_1_artist_ids = get_artist_ids(
            conn,
            data.team_1_id,
            data.team_1_artist_names
        )

        team_2_artist_ids = get_artist_ids(
            conn,
            data.team_2_id,
            data.team_2_artist_names
        )

        if team_1_artist_ids is None:
            raise HTTPException(
                status_code=400,
                detail="Team 1 doesn't own all selected artists"
            )

        if team_2_artist_ids is None:
            raise HTTPException(
                status_code=400,
                detail="Team 2 doesn't own all selected artists"
            )

        success, message = propose_a_trade(
            conn,
            data.team_1_id,
            data.team_2_id,
            team_1_artist_ids,
            team_2_artist_ids,
            data.waiver
        )

        if not success:
            raise HTTPException(status_code=400, detail=message)

        return {
            "success": True,
            "message": message
        }

    except HTTPException:
        raise
    except Exception as e:
        conn.rollback()
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/trades/{trade_request_id}/accept")
def accept_trade(trade_request_id: int):
    try:
        success, message = accept_a_trade(conn, trade_request_id)
        
        if not success:
            raise HTTPException(status_code=400, detail=message)
        
        return {"status": "success", "message": message}
    except Exception as e:
        conn.rollback()
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/trades/{trade_request_id}/reject")
def reject_trade(trade_request_id: int):
    try:
        success, message = reject_a_trade(conn, trade_request_id)
        
        if not success:
            raise HTTPException(status_code=400, detail=message)
        
        return {"status": "success", "message": message}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    conn = sqlite3.connect('testing.db', check_same_thread=False)
    cur = conn.cursor()
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)