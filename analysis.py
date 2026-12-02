"""What makes a song popular on Spotify?

Loads the raw CSV into an in-memory SQLite database, cleans it with SQL
(sql/clean.sql), runs the analysis queries (sql/queries.sql), measures how much of
popularity audio features and genre can explain, and saves tables and charts.

Run from the repo root:  python analysis.py
"""
import re
import sqlite3
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "output"
OUT.mkdir(exist_ok=True)

AUDIO = ["danceability", "energy", "loudness", "speechiness", "acousticness",
         "instrumentalness", "liveness", "valence", "tempo", "duration_min"]


def build_database() -> sqlite3.Connection:
    raw = pd.read_csv(ROOT / "data" / "spotify_songs.csv")
    con = sqlite3.connect(":memory:")
    raw.to_sql("raw_tracks", con, index=False)
    con.executescript((ROOT / "sql" / "clean.sql").read_text())
    return con


def run_queries(con: sqlite3.Connection) -> dict[str, pd.DataFrame]:
    sql = (ROOT / "sql" / "queries.sql").read_text()
    blocks = re.split(r"^-- name:\s*(\w+)\s*$", sql, flags=re.MULTILINE)
    results = {}
    for name, body in zip(blocks[1::2], blocks[2::2]):
        results[name] = pd.read_sql_query(body, con)
        results[name].to_csv(OUT / f"{name}.csv", index=False)
    return results


def r_squared(X: np.ndarray, y: np.ndarray) -> float:
    """Share of the variation in y that a straight-line (linear) model on X explains."""
    X = np.column_stack([np.ones(len(X)), X])
    beta = np.linalg.lstsq(X, y, rcond=None)[0]
    resid = y - X @ beta
    return 1 - (resid ** 2).sum() / ((y - y.mean()) ** 2).sum()


def explained_variance(tracks: pd.DataFrame) -> pd.DataFrame:
    """How much of popularity do audio features, genre and release year explain?"""
    rows = []
    for label, data in [("All tracks", tracks),
                        ("Excluding popularity = 0", tracks[tracks.track_popularity > 0])]:
        y = data.track_popularity.to_numpy(float)
        audio = ((data[AUDIO] - data[AUDIO].mean()) / data[AUDIO].std()).to_numpy()
        genre = pd.get_dummies(data.playlist_genre, drop_first=True).to_numpy(float)
        year = ((data[["release_year"]] - data[["release_year"]].mean())
                / data[["release_year"]].std()).to_numpy()
        rows.append({
            "dataset": label,
            "tracks": len(data),
            "audio_features_r2": round(r_squared(audio, y), 3),
            "genre_r2": round(r_squared(genre, y), 3),
            "release_year_r2": round(r_squared(year, y), 3),
            "audio_plus_genre_r2": round(r_squared(np.hstack([audio, genre]), y), 3),
        })
    out = pd.DataFrame(rows)
    out.to_csv(OUT / "explained_variance.csv", index=False)
    return out


def correlations(tracks: pd.DataFrame) -> pd.Series:
    corr = tracks[AUDIO + ["track_popularity"]].corr()["track_popularity"].drop("track_popularity")
    corr = corr.sort_values().round(3)
    corr.rename("correlation_with_popularity").to_csv(OUT / "feature_correlations.csv")
    return corr


def make_charts(r: dict[str, pd.DataFrame], corr: pd.Series) -> None:
    plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False})

    g = r["popularity_by_genre"].sort_values("avg_popularity")
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.barh(g["playlist_genre"], g["avg_popularity"], color="#2c7fb8")
    ax.set_xlabel("Average popularity (0-100)")
    ax.set_title("Average popularity by genre")
    fig.tight_layout()
    fig.savefig(OUT / "popularity_by_genre.png", dpi=150)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.barh(corr.index, corr.values, color=["#c0392b" if v < 0 else "#2c7fb8" for v in corr])
    ax.axvline(0, color="black", linewidth=0.8)
    ax.set_xlim(-1, 1)
    ax.set_xlabel("Correlation with popularity (1 = perfect, 0 = none)")
    ax.set_title("No audio feature is strongly linked to popularity")
    fig.tight_layout()
    fig.savefig(OUT / "feature_correlations.png", dpi=150)
    plt.close(fig)

    d = r["popularity_by_duration_band"]
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.bar(d["duration_band"].str[3:], d["avg_popularity"], color="#2c7fb8")
    ax.set_ylabel("Average popularity (0-100)")
    ax.set_title("Average popularity by song length")
    fig.tight_layout()
    fig.savefig(OUT / "popularity_by_duration.png", dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    con = build_database()
    results = run_queries(con)
    tracks = pd.read_sql_query("SELECT * FROM tracks", con)
    ev = explained_variance(tracks)
    corr = correlations(tracks)
    make_charts(results, corr)

    pd.set_option("display.width", 200)
    for name, table in results.items():
        print(f"\n== {name} ==")
        print(table.to_string(index=False))
    print("\n== explained_variance ==")
    print(ev.to_string(index=False))
    print("\n== feature_correlations ==")
    print(corr.to_string())
