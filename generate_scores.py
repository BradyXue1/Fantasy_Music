from billboard_charts import fetch_chart
import polars as pl
from clean_csv import split_artists, clean_artist_name

#Main function
def main():
    #Setup variables
    input_file = 'artists_cleaned.csv'
    output_file = 'scores.csv'  
    todays_date='2026-11-27'

    df = pl.read_csv(input_file)
    categories=['hot-100', 'pop-songs', 'r-b-hip-hop-songs', 'country-songs', 'latin-songs', 'rock-songs', 'dance-electronic-songs']
    results = {artist: 0 for artist in df['artist']}

    for category in categories:
        print(f"Scoring {category} chart")
        try:
            rows = fetch_chart(category, date=todays_date)
            for row in rows:
                artists=set()
                artist_string = row['Artist']
                individual_artists = split_artists(artist_string)
                for artist in individual_artists:
                    artists.add(artist)
                for artist in artists:
                    if artist in results:
                        results[artist] += 1
        except Exception as e:
            print(f"{category}: {e}")

if __name__ == '__main__':
    main()
