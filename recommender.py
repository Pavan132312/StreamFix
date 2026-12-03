
import pandas as pd
from sklearn.preprocessing import MultiLabelBinarizer
from sklearn.metrics.pairwise import cosine_similarity


# ========================================
# 1. LOAD DATASETS
# ========================================

movies = pd.read_csv("dataset/movies.csv")
ratings = pd.read_csv("dataset/ratings.csv")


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


# ========================================
# 4. SEPARATE MOVIE GENRES
# ========================================

movies["genres_list"] = movies["genres"].fillna("").apply(
    lambda x: x.split("|") if x else []
)


# ========================================
# 5. CONVERT GENRES INTO NUMBERS
# ========================================

mlb = MultiLabelBinarizer()

genre_matrix = mlb.fit_transform(movies["genres_list"])

available_genres = list(mlb.classes_)


# ========================================
# 6. CALCULATE MOVIE SIMILARITY
# ========================================

similarity = cosine_similarity(genre_matrix)


# ========================================
# 7. CALCULATE RATING SCORES
# ========================================

rating_count = movies["rating_count"]

rating_scores = (
    (movies["average_rating"] / 5) *
    (rating_count / (rating_count + 20))
)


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

    genre_scores = similarity[movie_index]

    final_scores = (
        0.7 * genre_scores +
        0.3 * rating_scores
    )

    scores = list(enumerate(final_scores))

    scores = sorted(
        scores,
        key=lambda x: x[1],
        reverse=True
    )

    scores = [
        item for item in scores
        if item[0] != movie_index
    ][:top_n]

    recommended_indices = [
        item[0] for item in scores
    ]

    return movies.iloc[recommended_indices][
        ["title", "genres", "average_rating", "rating_count"]
    ]


# ========================================
# 9. GENRE-BASED RECOMMENDATIONS
# ========================================

def recommend_by_genre(genre, top_n=10):

    genre = genre.strip().lower()

    # Find matching genre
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

    # Give higher scores to movies belonging to this genre
    genre_scores = genre_matrix[:, genre_index]

    final_scores = (
        0.7 * genre_scores +
        0.3 * rating_scores.to_numpy()
    )

    scores = list(enumerate(final_scores))

    # Keep only movies belonging to the selected genre
    scores = [
        item for item in scores
        if genre_scores[item[0]] == 1
    ]

    scores = sorted(
        scores,
        key=lambda x: x[1],
        reverse=True
    )[:top_n]

    recommended_indices = [
        item[0] for item in scores
    ]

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

    # Support inputs such as "Horror movie"
    genre_query = query.lower()

    for suffix in [" movies", " movie"]:
        if genre_query.endswith(suffix):
            genre_query = genre_query[:-len(suffix)].strip()
            break

    # Check whether the input is a genre
    if genre_query in [g.lower() for g in available_genres]:
        return recommend_by_genre(genre_query, top_n)

    # Otherwise, search for a movie title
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
