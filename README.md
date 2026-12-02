# What Makes a Song Popular on Spotify? (SQL + Python)

## Business question

A music streaming team wants to know whether the **sound of a song** (danceability, energy, loudness and so on) predicts how popular it is, or whether other things, such as genre and artist, matter more.

## Key findings

| # | Finding | Evidence |
|---|---|---|
| 1 | **Audio features explain very little of popularity.** | The 10 audio features together explain 5.8% of the variation in popularity (4.6% when songs with popularity 0 are excluded). |
| 2 | **Genre explains a little more than any single feature, but still not much.** | Genre alone explains 3.0%. Audio features plus genre explain 7.9%. |
| 3 | **Pop is the most popular genre and EDM the least.** | Average popularity: pop 43.8, latin 42.6, rap 41.2, rock 40.1, r&b 37.5, EDM 31.7. |
| 4 | **Longer songs are slightly less popular.** | Under 3 minutes averages 42.2; 5 minutes or more averages 31.2. Duration has the strongest link of any feature (correlation -0.14). |
| 5 | **Instrumental tracks are less popular.** | Average instrumentalness is 0.032 among the most popular quarter of songs, against 0.118 among the least popular quarter (songs with popularity 0 excluded). |
| 6 | **Danceability barely differs between popular and unpopular songs.** | 0.663 in the top quarter against 0.648 in the bottom quarter (popularity 0 excluded). |
| 7 | **Artist looks like a bigger factor than sound.** | Among artists with at least 10 tracks, Billie Eilish averages 77 popularity across 26 songs. This was not modelled, so it is a lead and not a result. |

![Correlation of audio features with popularity](output/feature_correlations.png)

**Takeaway:** you cannot predict popularity from how a song sounds. About 92% of the variation is left unexplained, so popularity probably depends on things this dataset does not contain, such as the artist's existing audience, playlist placement and marketing.

## Data cleaning

| Step | Result |
|---|---|
| Raw rows | 32,833 |
| Duplicate tracks (same song on several playlists), kept one row per track with `ROW_NUMBER()` | 28,356 unique tracks |
| Rows with no track name or artist, removed | 4 |
| Clean tracks used | **28,352** |
| Tracks with popularity = 0 | 2,616 (9.2%). Kept in the main analysis, and excluded in a second check to see whether results change. |

## Limits of this analysis

- **Popularity is a snapshot** from when the data was collected (the dataset is from 2020). It is not a lifetime stream count.
- **Genre is the genre of the playlist,** not of the song. 1,687 songs appeared in playlists of more than one genre, and after removing duplicates each keeps one of them.
- **The songs are a sample from playlists,** not every song on Spotify, so results describe this sample.
- **Linear models only.** R-squared here comes from straight-line models. A non-linear model might find more structure. I did not test that.
- **Correlation is not causation.** None of this shows what makes a song popular, only what goes with popularity in this data.
- **Decade pattern.** Average popularity dips for songs released in the 2000s (31.9) and rises again for the 2010s (40.4). Older songs that sit on playlists are a selected group, so I did not read anything into this.

## How it works

1. `analysis.py` loads the CSV into an in-memory SQLite database.
2. `sql/clean.sql` builds the clean `tracks` table (removes duplicates and rows with no name).
3. `sql/queries.sql` runs 6 analysis queries (CTEs, `NTILE`, `CASE`, `HAVING`).
4. The script measures how much of popularity audio features and genre explain (R-squared with NumPy), then saves result tables and charts to `output/`.

## Run it

```bash
pip install pandas numpy matplotlib
python analysis.py
```

## Project structure

```
data/spotify_songs.csv   raw data (32,833 rows, 23 columns)
sql/clean.sql            cleaning: dedupe and build the tracks table
sql/queries.sql          analysis queries
analysis.py              runs everything, measures explained variance, makes charts
output/                  result tables (CSV) and charts (PNG)
```

## Data source

[TidyTuesday Spotify songs dataset, 2020-01-21](https://github.com/rfordatascience/tidytuesday/tree/master/data/2020/2020-01-21), built from the Spotify API. Credit goes to the TidyTuesday project and its contributors.

## Tools

Python (pandas, NumPy, matplotlib), SQL (SQLite: window functions `ROW_NUMBER` and `NTILE`, CTEs, `CASE`, aggregates).
