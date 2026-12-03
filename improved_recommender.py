import pandas as pd

movies = pd.read_csv("dataset/movies.csv")
ratings = pd.read_csv("dataset/ratings.csv")

# Calculate average rating and rating count
movie_stats = ratings.groupby("movieId")["rating"].agg(
    ["mean", "count"]
).reset_index()

# Rename columns
movie_stats = movie_stats.rename(columns={
    "mean": "average_rating",
    "count": "rating_count"
})

# Merge movie details and ratings
movie_data = pd.merge(movies, movie_stats, on="movieId")

# Keep movies with at least 50 ratings
popular_movies = movie_data[
    movie_data["rating_count"] >= 50
]

# Sort by average rating
popular_movies = popular_movies.sort_values(
    by="average_rating",
    ascending=False
)

print("TOP 10 HIGHLY RATED MOVIES:")
print(popular_movies[
    ["title", "average_rating", "rating_count"]
].head(10))