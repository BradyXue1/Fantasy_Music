import sqlite3

conn = sqlite3.connect('testing.db')
cur = conn.cursor()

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
        ("1", "The Strokes", "Rock"),
        ("1", "Shakira", "Dance"),
        ("2", "Drake", "Hot-100"),
        ("2", "Olivia Rodrigo", "Hot-100"),
        ("2", "Don Toliver", "Hip-Hop"),
        ("2", "Travis Scott", "Hip-Hop"),
        ("2", "Justin Bieber", "Pop"),
        ("2", "Morgan Wallen", "Country"),
        ("2", "Rauw Alejandro", "Latin"),
        ("2", "Malcolm Todd", "Rock"),
        ("2", "SZA", "Dance"),
        ("3", "BTS", "Hot-100"),
        ("3", "Michael Jackson", "Hot-100"),
        ("3", "YoungBoy Never Broke Again","Hip-Hop"),
        ("3","J. Cole","Hip-Hop"),
        ("3","MF DOOM","Pop"),
        ("3","Zach Bryan","Country"),
        ("3","Kanye West","Latin"),
        ("3","Oliver Tree","Rock"),
        ("3","fakemink","Dance")
""")

conn.commit()
conn.close()