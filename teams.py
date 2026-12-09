from generate_scores import score_today



def set_example_teams():
    # Example teams for testing purposes
    teams = {
        "Team A": {"Hot-100": ["Ella Langely", "Tate McRae"],
                   "Hip-Hop": ["Drake", "Kendrick Lamar"],
                   "Pop": ["Taylor Swift"],
                   "Country": ["Luke Combs"],
                   "Latin": ["Karol G"],
                    "Rock": ["Not A Real Artist"],
                    "Dance": ["Calvin Harris"]
                   },
        "Team B": {"Hot-100": ["Olivia Rodrigo", "Dua Lipa"],
                   "Hip-Hop": ["Future", "Don Toliver"],
                   "Pop": ["Zara Larsson"],
                    "Country": ["Morgan Wallen"],
                    "Latin": ["Bad Bunny"],
                    "Rock": ["Zach Bryan"],
                    "Dance": ["Tame Impala"]
                   }
    }
    return teams

def score_teams(teams):
    results = score_today()
    for team in teams:
        for category in range(0,len(results)):
            res = results[category]
            for artist in team[category]:
                # Here you would implement the logic to score each artist based on their performance in the charts
                if artist in res['artist'].to_list():
                    1+1=2    
                pass
    return 0
def main():
    results = score_today()
    print(results)
    

if __name__ == '__main__':
    main()