#Janky polars setup 
import os
os.environ["POLARS_SKIP_CPU_CHECK"] = "1"

import polars as pl
from scoring_functions import score_today

categories = ['Hot-100', 'Hip-Hop', 'Pop', 'Country', 'Latin']

def score_teams(teams):
    results = score_today()
    for team in teams:
        chart=0
        for category in categories:
            res = results[chart]
            #This is the table of artists, scores, unique songs, and chart from generate_scores.py
            for artist in teams[team].get(category):
                if artist in res['artist'].to_list():
                    matching_artists = res['artist'].to_list()
                found = artist in matching_artists
                print(f"Team {team}, {category}: Looking for '{artist}' - Found: {found}")
                if found:
                    score = res.filter(pl.col('artist') == artist)['score'].sum()
                    teams[team][category][artist] = score
            chart += 1
    return teams

def score_teams_from_csv(teams, file_suffix="_annual"):
    csv_map = {
        'Hot-100': f"data/artist_scores_hot-100{file_suffix}.csv",
        'Hip-Hop': f"data/artist_scores_r-b-hip-hop-songs{file_suffix}.csv",
        'Pop': f"data/artist_scores_pop-songs{file_suffix}.csv",
        'Country': f"data/artist_scores_country-songs{file_suffix}.csv",
        'Latin': f"data/artist_scores_latin-songs{file_suffix}.csv"
    }
    
    results = []
    for category in categories:
        filename = csv_map.get(category)
        try:
            df = pl.read_csv(filename)
            results.append(df)
            print(f"Loaded {filename}")
        except FileNotFoundError:
            print(f"Warning: {filename} not found")
            results.append(pl.DataFrame())  # Empty dataframe if file missing
    
    # Rest of the logic is identical
    for team in teams:
        chart = 0
        for category in categories:
            res = results[chart]
            if len(res) > 0:  # Check if dataframe is not empty
                for artist in teams[team].get(category):
                    if artist in res['artist'].to_list():
                        score = res.filter(pl.col('artist') == artist)['annual_score'].sum()
                        teams[team][category][artist] = score
            chart += 1
    return teams

def reset_teams(teams):
   for team in teams:
        for category in categories:
            for artist in teams[team][category]:
                teams[team][category][artist] = 0


def total_teams(teams):
    total_scores = {}
    for i in teams:
        total = 0
        for category in categories:
            total += sum(teams[i][category].values())
        print(f"{i} total score: {total}")
        total_scores[i] = total
    return total_scores
