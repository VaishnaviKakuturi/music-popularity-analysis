-- Analysis queries, run by analysis.py against the clean `tracks` table.
-- Each block starts with "-- name: <query_name>".

-- name: cleaning_summary
SELECT (SELECT COUNT(*) FROM raw_tracks)                          AS raw_rows,
       (SELECT COUNT(DISTINCT track_id) FROM raw_tracks)          AS distinct_tracks_in_raw,
       (SELECT COUNT(*) FROM tracks)                              AS clean_tracks,
       (SELECT COUNT(*) FROM tracks WHERE track_popularity = 0)   AS zero_popularity_tracks,
       ROUND(100.0 * (SELECT COUNT(*) FROM tracks WHERE track_popularity = 0)
             / (SELECT COUNT(*) FROM tracks), 1)                  AS zero_popularity_pct;

-- name: popularity_by_genre
SELECT playlist_genre,
       COUNT(*)                          AS tracks,
       ROUND(AVG(track_popularity), 1)   AS avg_popularity,
       ROUND(100.0 * AVG(track_popularity = 0), 1) AS pct_zero_popularity
FROM tracks
GROUP BY playlist_genre
ORDER BY avg_popularity DESC;

-- name: popularity_by_duration_band
SELECT CASE
         WHEN duration_min < 3 THEN '1. under 3 min'
         WHEN duration_min < 4 THEN '2. 3-4 min'
         WHEN duration_min < 5 THEN '3. 4-5 min'
         ELSE '4. 5 min or more'
       END AS duration_band,
       COUNT(*)                        AS tracks,
       ROUND(AVG(track_popularity), 1) AS avg_popularity
FROM tracks
GROUP BY duration_band
ORDER BY duration_band;

-- name: popularity_by_decade
SELECT (release_year / 10) * 10         AS decade,
       COUNT(*)                         AS tracks,
       ROUND(AVG(track_popularity), 1)  AS avg_popularity
FROM tracks
WHERE release_year >= 1970
GROUP BY decade
ORDER BY decade;

-- name: top_vs_bottom_quartile
-- Split tracks into popularity quartiles with NTILE, then compare average audio features
-- of the most popular quarter (4) with the least popular quarter (1).
WITH q AS (
  SELECT *, NTILE(4) OVER (ORDER BY track_popularity) AS popularity_quartile
  FROM tracks
  WHERE track_popularity > 0
)
SELECT popularity_quartile,
       COUNT(*)                          AS tracks,
       ROUND(AVG(track_popularity), 1)   AS avg_popularity,
       ROUND(AVG(duration_min), 2)       AS avg_duration_min,
       ROUND(AVG(energy), 3)             AS avg_energy,
       ROUND(AVG(danceability), 3)       AS avg_danceability,
       ROUND(AVG(acousticness), 3)       AS avg_acousticness,
       ROUND(AVG(instrumentalness), 3)   AS avg_instrumentalness,
       ROUND(AVG(valence), 3)            AS avg_valence
FROM q
WHERE popularity_quartile IN (1, 4)
GROUP BY popularity_quartile
ORDER BY popularity_quartile;

-- name: top_artists_by_avg_popularity
-- Artists with at least 10 tracks, ranked by average track popularity.
SELECT track_artist,
       COUNT(*)                        AS tracks,
       ROUND(AVG(track_popularity), 1) AS avg_popularity
FROM tracks
GROUP BY track_artist
HAVING COUNT(*) >= 10
ORDER BY avg_popularity DESC
LIMIT 10;
