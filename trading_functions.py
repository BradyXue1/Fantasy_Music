import sqlite3

conn = sqlite3.connect('testing.db')
cur = conn.cursor()

def trade(team_1_id, team_2_id, team_1_artist_ids, team_2_artist_ids):
    #team_1_artist_ids are the artists that are CURRENTLY ON TEAM 1 that will GO TO TEAM 2
    cur.commit()

if __name__ == "__main__":
    print('hi')