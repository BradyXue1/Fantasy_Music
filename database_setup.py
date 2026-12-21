import sqlite3
import polars as pl

conn = sqlite3.connect('testing.db')
cur = conn.cursor()


cur.execute("""
    CREATE TABLE owners(
        owner_id INTEGER PRIMARY KEY AUTOINCREMENT,
        owner_name TEXT UNIQUE NOT NULL
    )
""")

cur.execute("""
    CREATE TABLE teams(
        team_id INTEGER PRIMARY KEY AUTOINCREMENT,
        owner_id INTEGER NOT NULL,
        team_name TEXT NOT NULL,
        team_wins INTEGER DEFAULT 0,
        team_losses INTEGER DEFAULT 0,
        FOREIGN KEY (owner_id) REFERENCES owners(owner_id)
    )
""")

cur.execute("""
    CREATE TABLE artists(
        artist_id INTEGER PRIMARY KEY AUTOINCREMENT,
        team_id INTEGER NOT NULL,
        artist_name TEXT NOT NULL,
        artist_genre TEXT,
        FOREIGN KEY (team_id) REFERENCES teams(team_id)
    )
""")

cur.execute("""
    CREATE TABLE games(
        game_id INTEGER PRIMARY KEY AUTOINCREMENT,
        team_1_id INTEGER NOT NULL,
        team_2_id INTEGER NOT NULL,
        team_1_score REAL NOT NULL,
        team_2_score REAL NOT NULL,
        winner_id INTEGER NOT NULL,
        week INTEGER NOT NULL,
        game_date DATE,
        FOREIGN KEY (team_1_id) REFERENCES teams(team_id),
        FOREIGN KEY (team_2_id) REFERENCES teams(team_id),
        FOREIGN KEY (winner_id) REFERENCES teams(team_id)
    )
""")

cur.execute("""
    CREATE TABLE transactions(
        transaction_id INTEGER PRIMARY KEY AUTOINCREMENT,
        artist_id INTEGER NOT NULL,
        from_team_id INTEGER,
        to_team_id INTEGER NOT NULL,
        transaction_type TEXT NOT NULL,
        transaction_date DATE NOT NULL,
        notes TEXT,
        FOREIGN KEY (artist_id) REFERENCES artists(artist_id),
        FOREIGN KEY (from_team_id) REFERENCES teams(team_id),
        FOREIGN KEY (to_team_id) REFERENCES teams(team_id)
    )
""")

conn.commit()
conn.close()