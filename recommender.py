
import numpy as np
import pandas as pd
from pathlib import Path
from sklearn.preprocessing import MultiLabelBinarizer
from sklearn.metrics.pairwise import cosine_similarity


# ========================================
# 1. LOAD DATASETS (ONLY REQUIRED COLUMNS)
# ========================================

BASE_DIR = Path(__file__).resolve().parent
DATASET_DIR = BASE_DIR / "dataset"

movies = pd.read_csv(
    DATASET_DIR / "movies.csv",
    usecols=["movieId", "title", "genres"],
    dtype={"movieId": "int32"}
)

ratings = pd.read_csv(
    DATASET_DIR / "ratings.csv",
    usecols=["movieId", "rating"],
    dtype={"movieId": "int32", "rating": "float32"}
)


# ========================================
# 2. CALCULATE MOVIE RATINGS
# ========================================

movie_stats = ratings.groupby("movieId")["rating"].agg(
    ["mean", "count"]
).reset_index()

movie_stats = movie_stats.rename(columns={
    "mean": "average_rating",
    "count": "rating_count"
})

del ratings


# ========================================
# 3. COMBINE MOVIE DETAILS AND RATINGS
# ========================================

movies = pd.merge(
    movies,
    movie_stats,
    on="movieId",
    how="left"
)

movies["average_rating"] = movies["average_rating"].fillna(0)
movies["rating_count"] = movies["rating_count"].fillna(0)

del movie_stats


# ========================================
# 4. SEPARATE MOVIE GENRES
# ========================================

movies["genres_list"] = movies["genres"].fillna("").apply(
    lambda x: x.split("|") if x and x != "(no genres listed)" else []
)


# ========================================
# 5. CREATE SPARSE GENRE MATRIX
# ========================================

mlb = MultiLabelBinarizer(sparse_output=True)

genre_matrix = mlb.fit_transform(movies["genres_list"])

available_genres = list(mlb.classes_)


# ========================================
# 6. CALCULATE RATING SCORES
# ========================================

rating_count = movies["rating_count"].to_numpy(dtype=np.float32)
average_rating = movies["average_rating"].to_numpy(dtype=np.float32)

rating_scores = (
    (average_rating / 5) *
    (rating_count / (rating_count + 20))
)


# ========================================
# 7. HELPER: GET TOP MOVIE INDICES
# ========================================

def get_top_indices(scores, top_n=10, exclude_index=None):

    scores = np.asarray(scores).copy()

    if exclude_index is not None:
        scores[exclude_index] = -np.inf

    valid_indices = np.flatnonzero(np.isfinite(scores))

    if len(valid_indices) == 0:
        return []

    count = min(top_n, len(valid_indices))

    if count == len(valid_indices):
        selected = valid_indices
    else:
        selected = valid_indices[
            np.argpartition(scores[valid_indices], -count)[-count:]
        ]

    selected = selected[
        np.argsort(scores[selected])[::-1]
    ]

    return selected.tolist()


# ========================================
# 8. MOVIE-BASED RECOMMENDATIONS
# ========================================

def recommend_by_movie(movie_title, top_n=10):

    matches = movies[
        movies["title"].str.contains(
            movie_title,
            case=False,
            regex=False,
            na=False
        )
    ]

    if matches.empty:
        return None

    movie_index = matches.index[0]

    # Calculate similarity only for the selected movie.
    # No complete movie-to-movie matrix is stored.

    genre_scores = cosine_similarity(
        genre_matrix[movie_index],
        genre_matrix
    ).ravel()

    final_scores = (
        0.7 * genre_scores +
        0.3 * rating_scores
    )

    recommended_indices = get_top_indices(
        final_scores,
        top_n,
        exclude_index=movie_index
    )

    return movies.iloc[recommended_indices][
        ["title", "genres", "average_rating", "rating_count"]
    ]


# ========================================
# 9. GENRE-BASED RECOMMENDATIONS
# ========================================

def recommend_by_genre(genre, top_n=10):

    genre = genre.strip().lower()

    matching_genre = next(
        (
            item for item in available_genres
            if item.lower() == genre
        ),
        None
    )

    if matching_genre is None:
        return None

    genre_index = available_genres.index(matching_genre)

    genre_scores = genre_matrix[:, genre_index].toarray().ravel()

    final_scores = (
        0.7 * genre_scores +
        0.3 * rating_scores
    )

    # Only recommend movies belonging to this genre.

    final_scores[genre_scores == 0] = -np.inf

    recommended_indices = get_top_indices(
        final_scores,
        top_n
    )

    return movies.iloc[recommended_indices][
        ["title", "genres", "average_rating", "rating_count"]
    ]


# ========================================
# 10. MAIN RECOMMENDATION FUNCTION
# ========================================

def recommend_movies(query, top_n=10):

    query = query.strip()

    if not query:
        return None

    genre_query = query.lower()

    for suffix in [" movies", " movie"]:
        if genre_query.endswith(suffix):
            genre_query = genre_query[:-len(suffix)].strip()
            break

    if genre_query in [g.lower() for g in available_genres]:
        return recommend_by_genre(genre_query, top_n)

    return recommend_by_movie(query, top_n)


# ========================================
# 11. TEST THE RECOMMENDATION ENGINE
# ========================================

if __name__ == "__main__":

    print("\nMOVIE-BASED RECOMMENDATIONS:")
    print(recommend_movies("Toy Story"))

    print("\nGENRE-BASED RECOMMENDATIONS:")
    print(recommend_movies("Horror"))

    print("\nHORROR MOVIE INPUT:")
    print(recommend_movies("Horror movie"))
