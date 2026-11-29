#Janky polars setup 
import os
os.environ["POLARS_SKIP_CPU_CHECK"] = "1"

from billboard_charts import fetch_chart
import polars as pl
from clean_csv import split_artists, clean_artist_name
import polars as pl

#Setup values
chart_weights = {
    #hot-100 is weighted more heavily because the "captain" will be scored based on their
    #performance in the hot 100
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

#this function scores artists based on their performance in a given chart category
def score(chart_data, category):
    #the input dataframe chart_data is expected to have columns ['artist', 'song', 'chart', 'position']
    scores = (
        chart_data
        #This stuff is lowkey redundant but it's good to prevent the pipeline from breaking
        .select(['artist', 'song', 'chart', 'position'])
        .unique()
        .filter(pl.col('chart') == category)
        .with_columns(
            #makes a new column that represents the size of the chart for later
            pl.col('chart').map_elements(
                lambda x: chart_sizes.get(x, 100), 
                return_dtype=pl.Int64
            ).alias('size')
        )
        .with_columns(
            #makes new columns for the scores and the weights
            (pl.col('size') - pl.col('position') + 1).truediv(pl.col('size')/10).alias('position_points'),
            pl.col('chart').map_elements(
                lambda x: chart_weights.get(x, 1.0), 
                return_dtype=pl.Float64
            ).alias('weight')
        )
        .with_columns(
            #multiplies previously calculated scores and weights
            (pl.col('position_points') * pl.col('weight')).alias('points')
        )
        #groups by artist and sums the points while also getting a count on tracked songs
        .group_by('artist')
        .agg(
            pl.col('points').sum().alias('score'),
            pl.col('song').n_unique().alias('unique_songs')
        )
        .with_columns(
            pl.col('score').round(2)
        )
        #sorts
        .sort('score', descending=True)
    )
    return scores

#Main function
def main():
    #Setup variables
    input_file = 'artists_cleaned.csv'
    categories=['hot-100', 'pop-songs', 'r-b-hip-hop-songs', 'country-songs', 'latin-songs', 'rock-songs', 'dance-electronic-songs']
    todays_date='2026-11-27'
    #truncate_ragged_lines is necessary for reasons
    df = pl.read_csv(input_file, truncate_ragged_lines=True)
    for category in categories:
        #progress checker
        print(f"Scoring {category} chart")
        all_rows=[]
        try:
            rows = fetch_chart(category) #todays_date would be used here if needed
            for row in rows:
                #artists represents the artist(s) associated with any given song 
                artists=set()
                artist_string = row['Artist']
                individual_artists = split_artists(artist_string)
                for artist in individual_artists:
                    artists.add(artist)
                #all_rows is a list of dictionaries that will be converted to a dataframe
                for artist in artists:
                    all_rows.append({
                        'artist': artist,
                        'song': row['Song'],
                        'chart': category,
                        'position': row['Rank'],
                    })
        except Exception as e:
            print(f"{category}: {e}")
        #converts to dataframe, scores dataframe for chosen category, produces csv of results
        dataframe = pl.DataFrame(all_rows)
        result=score(dataframe, category)
        result.write_csv(f"artist_scores_{category}.csv")

if __name__ == '__main__':
    main()
