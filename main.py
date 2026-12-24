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
def get_team(team_id: int):
    try:
        # Get team info
        cur.execute("SELECT owner_id, team_name FROM teams WHERE team_id = ?", [team_id])
        team_data = cur.fetchone()
        if not team_data:
            raise HTTPException(status_code=404, detail="Team not found")
        
        owner_id, team_name = team_data
        
        # Get artists on this team
        cur.execute("SELECT artist_id, artist_name, artist_genre FROM artists WHERE team_id = ?", [team_id])
        artists = [{"artist_id": row[0], "artist_name": row[1], "artist_genre": row[2]} for row in cur.fetchall()]
        
        return {
            "team_id": team_id,
            "team_name": team_name,
            "owner_id": owner_id,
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