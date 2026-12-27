from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List
import sqlite3
from trading_functions import trade, switch_artist_genre
import os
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

#Pydantic Model for verification with trades, add drafting later
class TradeRequest(BaseModel):
    team_1_id: int
    team_2_id: int
    team_1_artist_ids: List[int]
    team_2_artist_ids: List[int]
    waiver: bool

@app.get("/teams/{team_id}/roster")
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

@app.get("/artists/{artist_id}")
def get_artist(artist_id: int):
    try:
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
            WHERE a.artist_id = ?
            GROUP BY a.artist_id, a.artist_name, a.team_id,
                     t.team_name, a.artist_genre, s.week_number
            ORDER BY s.week_number DESC
        """, [artist_id])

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

@app.get("/transactions/{team_id}")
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
    
@app.get("/games/{week_id}/team/{team_id}")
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

@app.get("/artists/waiver")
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

@app.post("/trades")
def execute_trade(trade_req: TradeRequest):
    try:
        success, message = trade(
            conn,
            trade_req.team_1_id,
            trade_req.team_2_id,
            trade_req.team_1_artist_ids,
            trade_req.team_2_artist_ids,
            trade_req.waiver
        )
        
        if not success:
            raise HTTPException(status_code=400, detail=message)
        
        return {
            "status": "success",
            "team_1_id": trade_req.team_1_id,
            "team_2_id": trade_req.team_2_id,
            "waiver": trade_req.waiver
        }
    except HTTPException as he:
        raise he
    except Exception as e:
        conn.rollback()
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/artists/{artist_id}/genre/{new_genre}")
def change_artist_genre(artist_id: int, new_genre: str):
    if new_genre not in {
        "Hot-100",
        "Hip-Hop",
        "Pop",
        "Country",
        "Latin",
        "Bench",
    }: raise HTTPException(status_code=400, detail="invalid genre")
        
    success, message = switch_artist_genre(conn, artist_id, new_genre)
    if not success:
        raise HTTPException(status_code=400, detail=message)
    return {"status": "success", "message": message}

if __name__ == "__main__":
    conn = sqlite3.connect('testing.db', check_same_thread=False)
    cur = conn.cursor()
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)