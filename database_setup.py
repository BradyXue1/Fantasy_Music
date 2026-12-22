import sqlite3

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

cur.execute("""
    INSERT INTO owners (owner_name) VALUES
        ('Ahmed and Peter'),
        ('Bentley'),
        ('Colby and Jude')
""")

cur.execute("""
    INSERT INTO teams (owner_id, team_name) VALUES
        (1, 'Team Ahmed and Peter'),
        (2, 'Team Bentley'),
        (3, 'Team Colby and Jude')
""")

cur.execute("""
    INSERT INTO artists (team_id, artist_name, artist_genre) VALUES
        ("1", "Bruno Mars", "Hot-100"),
        ("1", "Tame Impala", "Hot-100"),
        ("1", "Kendrick Lamar", "Hip-Hop"),
        ("1", "Tyler", "Hip-Hop"),
        ("1", "Zara Larsson", "Pop"),
        ("1", "Ella Langley", "Country"),
        ("1", "Bad Bunny", "Latin"),
        ("2", "Drake", "Hot-100"),
        ("2", "Olivia Rodrigo", "Hot-100"),
        ("2", "Don Toliver", "Hip-Hop"),
        ("2", "Travis Scott", "Hip-Hop"),
        ("2", "Justin Bieber", "Pop"),
        ("2", "Morgan Wallen", "Country"),
        ("2", "Rauw Alejandro", "Latin"),
        ("3", "BTS", "Hot-100"),
        ("3", "Michael Jackson", "Hot-100"),
        ("3", "YoungBoy Never Broke Again","Hip-Hop"),
        ("3","J. Cole","Hip-Hop"),
        ("3","MF DOOM","Pop"),
        ("3","Zach Bryan","Country"),
        ("3","Kanye West","Latin")
""")

conn.commit()
conn.close()