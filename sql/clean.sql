-- Builds the clean `tracks` table from `raw_tracks`.
--
-- The same track can appear on several playlists, so raw_tracks has repeated track_id values.
-- ROW_NUMBER() keeps one row per track_id: the row with the highest popularity.
-- (A track's popularity is a property of the track, so it is the same on every row
--  for almost all tracks; the tie-break only matters for the few where it differs.)
DROP TABLE IF EXISTS tracks;

CREATE TABLE tracks AS
WITH ranked AS (
  SELECT *,
         ROW_NUMBER() OVER (
           PARTITION BY track_id
           ORDER BY track_popularity DESC, playlist_id
         ) AS rn
  FROM raw_tracks
  WHERE track_name IS NOT NULL            -- 5 rows have no name or artist
)
SELECT track_id,
       track_name,
       track_artist,
       track_popularity,
       playlist_genre,
       CAST(SUBSTR(track_album_release_date, 1, 4) AS INTEGER) AS release_year,
       danceability, energy, loudness, speechiness, acousticness,
       instrumentalness, liveness, valence, tempo,
       duration_ms / 60000.0 AS duration_min
FROM ranked
WHERE rn = 1;
