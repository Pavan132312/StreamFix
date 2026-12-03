import pandas as pd

movies = pd.read_csv("dataset/movies.csv")
ratings = pd.read_csv("dataset/ratings.csv")

# Count ratings for each movie
movie_counts = ratings.groupby("movieId")["rating"].count()

# Convert counts into a DataFrame
movie_counts = movie_counts.reset_index()

# Rename rating column
movie_counts = movie_counts.rename(
    columns={"rating": "rating_count"}
)

# Connect movie titles with rating counts
popular_movies = pd.merge(movie_counts, movies, on="movieId")

# Display top 10 movies
popular_movies = popular_movies.sort_values(
    by="rating_count", ascending=False
)

print(popular_movies[["title", "rating_count"]].head(10))