#Janky polars setup 
import os
os.environ["POLARS_SKIP_CPU_CHECK"] = "1"

import polars as pl
from generate_scores import score_today

categories = ['Hot-100', 'Hip-Hop', 'Pop', 'Country', 'Latin', 'Rock', 'Dance']

def set_example_teams():
    # Example teams for testing purposes
    teams = {
        "Team A": {"Hot-100": {"Ella Langley": 0, "The Orchestra & Chorus Of Gordon Jenkins": 0},
                   "Hip-Hop": {"Drake": 0, "Kendrick Lamar": 0},
                   "Pop": {"Taylor Swift": 0},
                   "Country": {"Luke Combs": 0},
                   "Latin": {"Karol G": 0},
                    "Rock": {"Not A Real Artist": 0},
                    "Dance": {"Calvin Harris": 0}
                   },
        "Team B": {"Hot-100": {"Olivia Rodrigo": 0, "Phoebe Bridgers": 0},
                   "Hip-Hop": {"Kid Cudi": 0, "J. Cole": 0},
                   "Pop": {"Lana Del Rey": 0},
                    "Country": {"Shaboozey": 0},
                    "Latin": {"Bad Bunny": 0},
                    "Rock": {"Mitski": 0},
                    "Dance": {"Tame Impala": 0}
                   }
    }
    return teams

def score_teams(teams):
    results = score_today()
    for team in teams:
        chart=0
        for category in categories:
            res = results[chart]
            #This is the table of artists, scores, unique songs, and chart from generate_scores.py
            for artist in teams[team].get(category):
                if artist in res['artist'].to_list():
                    score = res.filter(pl.col('artist') == artist)['score'].sum()
                    teams[team][category][artist] = score
            chart += 1
    return teams

def reset_teams(teams):
   for team in teams:
        for category in categories:
            for artist in teams[team][category]:
                teams[team][category][artist] = 0

def main():
    teams = set_example_teams()
    print(score_teams(teams))
    reset_teams(teams)

if __name__ == '__main__':
    main()