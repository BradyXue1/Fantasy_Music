import os
os.environ["POLARS_SKIP_CPU_CHECK"] = "1"

import polars as pl
import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt

data=pl.read_csv('Fantasy_Music/data/artist_scores_hot-100_weekly.csv')
data=data.with_columns(pl.col('date').str.to_date())

artists_to_plot = {"Ella Langley", "Drake", "Olivia Rodrigo", "Morgan Wallen", "Olivia Dean", 
                   "Bruno Mars", "Noah Kahan", "Taylor Swift", "Zara Larsson", "Luke Combs"}

# Filter to only those artists
filtered_data = data.filter(pl.col('artist').is_in(artists_to_plot))
filtered_data=filtered_data.to_pandas()

plt.figure(figsize=(12, 6))

# Plot with better styling
sns.lineplot(x='date', y='score', hue='artist', data=filtered_data, linewidth=2.5)

# Move legend outside the plot area
plt.legend(bbox_to_anchor=(1.05, 1), loc='upper left', frameon=True)

# Remove top and right spines for cleaner look
sns.despine()

# Rotate x-axis labels so dates don't overlap
plt.xticks(rotation=45, ha='right')

# Add labels
plt.xlabel('Date', fontsize=12)
plt.ylabel('Score', fontsize=12)
plt.title('Artist Scores Over Time (Hot 100)', fontsize=14)

# Add grid for easier reading
plt.grid(True, alpha=0.3, axis='y')

# Adjust layout to prevent label cutoff
plt.tight_layout()

plt.show()
