from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List
import sqlite3

app = FastAPI()
conn = sqlite3.connect('testing.db', check_same_thread=False)
cur = conn.cursor()

#Pydantic Model for verification with trades, add drafting later
class TradeRequest(BaseModel):
    team_1_id: int
    team_2_id: int
    team_1_artist_ids: List[int]
    team_2_artist_ids: List[int]
    waiver: bool

@app.get("/teams/{team_id}")
def get_team(team_id: int, week: int = None):
    try:
        cur.execute("SELECT team_name FROM teams WHERE team_id = ?", [team_id])
        team_name = cur.fetchone()[0]
        
        # Get artists with total score and current week score
        cur.execute("""
            SELECT a.artist_id, a.artist_name, a.artist_genre, 
                   COALESCE(SUM(s.score_points), 0) as total_score,
                   COALESCE(SUM(CASE WHEN s.week_number = ? THEN s.score_points ELSE 0 END), 0) as week_score
            FROM artists a
            LEFT JOIN artist_scores s ON a.artist_id = s.artist_id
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
            "week": week,
            "artists": artists
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    
@app.get("/teams")
def get_all_teams():
    try:
        cur.execute("SELECT team_id, team_name, owner_id FROM teams")
        teams = cur.fetchall()
        return [{"team_id": t[0], "team_name": t[1], "owner_id": t[2]} for t in teams]
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)