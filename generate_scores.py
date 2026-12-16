#Janky polars setup 
import os
os.environ["POLARS_SKIP_CPU_CHECK"] = "1"

from billboard_charts import fetch_chart
import polars as pl
from clean_csv import split_artists, clean_artist_name

#Setup values
categories=['hot-100', 
            'r-b-hip-hop-songs', 
            'pop-songs', 
            'country-songs', 
            'latin-songs', 
            'rock-songs', 
            'dance-electronic-songs']

chart_weights = {
    #hot-100 is weighted more heavily because the "captains" will be scored based on their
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
            pl.col('song').n_unique().alias('unique_songs'),
            pl.col('chart').first().alias('chart')
        )
        .with_columns(
            pl.col('score').round(2)
        )
        #sorts
        .sort('score', descending=True)
    )
    return scores

#This is the function that will be used in score_teams.py, it scores based on the current date
def score_today():
    #A list that will hold scored dataframes
    results=[]
    for category in categories:
        #progress checker
        print(f"Scoring {category} chart")
        all_rows=[]
        try:
            rows = fetch_chart(category)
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
        results.append(result)
        #result.write_csv(f"artist_scores_{category}.csv")
    return results

def score_date(date):
    results=[]
    for category in categories:
        #progress checker
        print(f"Scoring {date} {category} chart")
        all_rows=[]
        try:
            rows = fetch_chart(category, date=date)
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
        results.append(result)
    return results


def score_year():
    dates=['2026-01-03', '2026-01-10', '2026-01-17', '2026-01-23', '2026-01-30',
        '2026-02-07', '2026-02-14', '2026-02-21', '2026-02-28',
        '2026-03-07', '2026-03-14', '2026-03-21', '2026-03-28',
        '2026-04-04', '2026-04-11', '2026-04-18', '2026-04-25',
        '2026-05-02', '2026-05-09', '2026-05-16', '2026-05-23', '2026-05-30',
        '2026-06-06', '2026-06-13', '2026-06-20', '2026-06-27',
        '2026-07-04', '2026-07-11', '2026-07-18', '2026-07-25',
        '2026-08-01', '2026-08-08', '2026-08-15', '2026-08-22', '2026-08-29',
        '2026-09-05', '2026-09-12', '2026-09-19', '2026-09-26',
        '2026-10-03', '2026-10-10', '2026-10-17', '2026-10-24', '2026-10-31',
        '2026-11-07', '2026-11-14', '2026-11-21', '2026-11-28',
        '2026-12-05', '2026-12-12']
    all_scores = []
    for date in dates:
        print(f"--- Processing week of {date} ---")
        try:
            week_results = score_date(date)
            week_results = [df.with_columns(pl.lit(date).alias("date")) for df in week_results]
            all_scores.extend(week_results)
        except Exception as e:
            print(f"Error processing {date}: {e}")
    
    # Keep weekly structure
    print("\n--- Saving weekly data by chart ---")
    combined = pl.concat(all_scores)
    
    # Save one CSV per chart with weekly rows
    for category in categories:
        category_scores = (
            combined
            .filter(pl.col('chart') == category)
            .group_by('date', 'artist')
            .agg(
                pl.col('score').sum().alias('score'),
                pl.col('unique_songs').sum().alias('unique_songs')
            )
            .sort('date', 'score', descending=[False, True])
        )
        
        filename = f"artist_scores_{category}_weekly.csv"
        category_scores.write_csv(filename)
        print(f"Saved {filename} with {len(category_scores)} rows")

def score_year_aggregated():
    dates=['2026-01-03', '2026-01-10', '2026-01-17', '2026-01-23', '2026-01-30',
        '2026-02-07', '2026-02-14', '2026-02-21', '2026-02-28',
        '2026-03-07', '2026-03-14', '2026-03-21', '2026-03-28',
        '2026-04-04', '2026-04-11', '2026-04-18', '2026-04-25',
        '2026-05-02', '2026-05-09', '2026-05-16', '2026-05-23', '2026-05-30',
        '2026-06-06', '2026-06-13', '2026-06-20', '2026-06-27',
        '2026-07-04', '2026-07-11', '2026-07-18', '2026-07-25',
        '2026-08-01', '2026-08-08', '2026-08-15', '2026-08-22', '2026-08-29',
        '2026-09-05', '2026-09-12', '2026-09-19', '2026-09-26',
        '2026-10-03', '2026-10-10', '2026-10-17', '2026-10-24', '2026-10-31',
        '2026-11-07', '2026-11-14', '2026-11-21', '2026-11-28',
        '2026-12-05', '2026-12-12']
    all_scores = []
    for date in dates:
        print(f"--- Processing week of {date} ---")
        try:
            week_results = score_date(date)
            all_scores.extend(week_results)
        except Exception as e:
            print(f"Error processing {date}: {e}")
    
    # Aggregate in memory
    print("\n--- Aggregating annual results by chart ---")
    combined = pl.concat(all_scores)
    
    # Save one CSV per chart
    for category in categories:
        category_scores = (
            combined
            .filter(pl.col('chart') == category)  # Filter by chart
            .group_by('artist')
            .agg(
                pl.col('score').sum().alias('annual_score'),
                pl.col('unique_songs').sum().alias('total_unique_songs')
            )
            .sort('annual_score', descending=True)
        )
        
        filename = f"artist_scores_{category}_annual.csv"
        category_scores.write_csv(filename)
        print(f"Saved {filename} with {len(category_scores)} artists")


if __name__ == '__main__':
    score_year()

