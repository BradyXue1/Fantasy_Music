import os
os.environ["POLARS_SKIP_CPU_CHECK"] = "1"

from billboard_charts import fetch_chart
import polars as pl
from clean_csv import split_artists, clean_artist_name
import polars as pl
chart_weights = {
    'hot-100': 1.5,
    'pop-songs': 1.0,
    'r-b-hip-hop-songs': 1.0,
    'country-songs': 1.0,
    'latin-songs': 1.0,
    'rock-songs': 1.0,
    'dance-electronic-songs': 1.0
}

chart_sizes = {
    'hot-100': 100,
    'pop-songs': 40,
    'r-b-hip-hop-songs': 50,
    'country-songs': 50,
    'latin-songs': 50,
    'rock-songs': 50,
    'dance-electronic-songs': 25
}

def score(chart_data, category):
    """
    chart_data: DataFrame with columns ['artist', 'song', 'chart', 'position']
    """
    
    scores = (
        chart_data
        .select(['artist', 'song', 'chart', 'position'])
        .unique()
        .filter(pl.col('chart') == category)
        .with_columns(
            # Look up chart size and calculate position points
            pl.col('chart').map_elements(
                lambda x: chart_sizes.get(x, 100), 
                return_dtype=pl.Int64
            ).alias('size')
        )
        .with_columns(
            (pl.col('size') - pl.col('position') + 1).truediv(pl.col('size')/10).alias('position_points'),
            pl.col('chart').map_elements(
                lambda x: chart_weights.get(x, 1.0), 
                return_dtype=pl.Float64
            ).alias('weight')
        )
        .with_columns(
            (pl.col('position_points') * pl.col('weight')).alias('points')
        )
        .group_by(['artist', 'song'])
        .agg(pl.col('points').max().alias('points'))
        .group_by('artist')
        .agg(
            pl.col('points').sum().alias('score'),
            pl.col('song').n_unique().alias('unique_songs')
        )
        .with_columns(
            pl.col('score').round(2)
        )
        .sort('score', descending=True)
    )
    return scores

#Main function
def main():
    #Setup variables
    input_file = 'artists_cleaned.csv'
    todays_date='2026-11-27'

    df = pl.read_csv(input_file, truncate_ragged_lines=True)
    categories=['hot-100', 'pop-songs', 'r-b-hip-hop-songs', 'country-songs', 'latin-songs', 'rock-songs', 'dance-electronic-songs']

    for category in categories:
        print(f"Scoring {category} chart")
        all_rows=[]
        try:
            rows = fetch_chart(category) #date=today's date?
            for row in rows:
                artists=set()
                artist_string = row['Artist']
                individual_artists = split_artists(artist_string)
                for artist in individual_artists:
                    artists.add(artist)
                for artist in artists:
                    all_rows.append({
                        'artist': artist,
                        'song': row['Song'],
                        'chart': category,
                        'position': row['Rank'],
                    })
        except Exception as e:
            print(f"{category}: {e}")
        dataframe = pl.DataFrame(all_rows)
        result=score(dataframe, category)
        result.write_csv(f"artist_scores_{category}.csv")


if __name__ == '__main__':
    main()
