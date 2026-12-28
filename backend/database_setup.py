import os
os.environ["POLARS_SKIP_CPU_CHECK"] = "1"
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
        team_ties INTEGER DEFAULT 0,
        FOREIGN KEY (owner_id) REFERENCES owners(owner_id)
    )
""")

cur.execute("""
    CREATE TABLE artists(
        artist_id INTEGER PRIMARY KEY AUTOINCREMENT,
        team_id INTEGER NOT NULL DEFAULT 1,
        watchlist_team_id INTEGER DEFAULT 1,
        artist_name TEXT NOT NULL,
        artist_genre TEXT,
        FOREIGN KEY (team_id) REFERENCES teams(team_id),
        FOREIGN KEY (watchlist_team_id) REFERENCES teams(team_id)
    )
""")

cur.execute("""
    CREATE TABLE artist_scores(
        score_id INTEGER PRIMARY KEY AUTOINCREMENT,
        artist_id INTEGER NOT NULL,
        week_number INTEGER NOT NULL,
        chart TEXT DEFAULT 'hot-100',
        score_points REAL DEFAULT 0.0,
        UNIQUE(artist_id, week_number, chart),
        FOREIGN KEY (artist_id) REFERENCES artists(artist_id)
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
        FOREIGN KEY (artist_id) REFERENCES artists(artist_id),
        FOREIGN KEY (from_team_id) REFERENCES teams(team_id),
        FOREIGN KEY (to_team_id) REFERENCES teams(team_id)
    )
""")

cur.execute("""
    CREATE TABLE trade_requests (
        trade_request_id INTEGER PRIMARY KEY AUTOINCREMENT,
        team_1_id INTEGER NOT NULL,
        team_2_id INTEGER NOT NULL,
        team_1_artist_ids TEXT NOT NULL,  -- JSON array
        team_2_artist_ids TEXT NOT NULL,  -- JSON array
        waiver INTEGER DEFAULT 0,
        status TEXT DEFAULT 'pending',    -- pending, accepted, rejected
        created_date TEXT NOT NULL,
        decision_date TEXT,
        FOREIGN KEY (team_1_id) REFERENCES teams(team_id),
        FOREIGN KEY (team_2_id) REFERENCES teams(team_id)
    )
""")

cur.execute("""
    INSERT INTO owners (owner_name) VALUES
        ('Waiver Wire'),
        ('Ahmed and Peter'),
        ('Bentley'),
        ('Colby and Jude')
""")

cur.execute("""
    INSERT INTO teams (owner_id, team_name) VALUES
        (1, 'Waiver Wire'),
        (2, 'Team Ahmed and Peter'),
        (3, 'Team Bentley'),
        (4, 'Team Colby and Jude')
""")

cur.execute("""
    INSERT INTO artists (team_id, artist_name, artist_genre) VALUES
        ("2", "Bruno Mars", "Hot-100"),
        ("2", "Tame Impala", "Hot-100"),
        ("2", "Kendrick Lamar", "Hip-Hop"),
        ("2", "Tyler, The Creator", "Hip-Hop"),
        ("2", "Zara Larsson", "Pop"),
        ("2", "Ella Langley", "Country"),
        ("2", "Bad Bunny", "Latin"),
        ("3", "Drake", "Hot-100"),
        ("3", "Olivia Rodrigo", "Hot-100"),
        ("3", "Don Toliver", "Hip-Hop"),
        ("3", "Travis Scott", "Hip-Hop"),
        ("3", "Justin Bieber", "Pop"),
        ("3", "Morgan Wallen", "Country"),
        ("3", "Rauw Alejandro", "Latin"),
        ("4", "BTS", "Hot-100"),
        ("4", "Michael Jackson", "Hot-100"),
        ("4", "YoungBoy Never Broke Again","Hip-Hop"),
        ("4","J. Cole","Hip-Hop"),
        ("4","MF DOOM","Pop"),
        ("4","Zach Bryan","Country"),
        ("4","Kanye West","Latin")
""")

dataset=pl.read_csv("data/artists_cleaned.csv", has_header=False)
for name in dataset.to_series(0):
# Check if artist already exists
    cur.execute("SELECT COUNT(*) FROM artists WHERE artist_name = ?", (name,))
    exists = cur.fetchone()[0] > 0
    if not exists:
        cur.execute("INSERT INTO artists (artist_name) VALUES (?)", (name,))

conn.commit()
conn.close()

#To-Do: move/switch positions, watchlist, draft