
import os
import requests
import time
import re
from dotenv import load_dotenv


# Load API key from .env
load_dotenv()

TMDB_API_KEY = os.getenv("TMDB_API_KEY")

BASE_URL = "https://api.themoviedb.org/3"


def search_movies(movie_name):

    if not TMDB_API_KEY:
        print("TMDB API key not found!")
        return []

    url = f"{BASE_URL}/search/movie"

    params = {
        "api_key": TMDB_API_KEY,
        "query": movie_name,
        "include_adult": False
    }

    # Retry up to 3 times if the connection fails
    for attempt in range(3):

        try:
            response = requests.get(
                url,
                params=params,
                timeout=30
            )

            response.raise_for_status()

            data = response.json()

            return data.get("results", [])

        except requests.RequestException as error:

            print(f"TMDB attempt {attempt + 1} failed:", error)

            if attempt < 2:
                time.sleep(2)

    return []


def get_movie_poster(movie_name):

    # Remove release year, e.g. (1999)
    clean_name = re.sub(r"\s*\(\d{4}\)$", "", movie_name).strip()

    print("Searching TMDB for:", clean_name)

    movies = search_movies(clean_name)

    for movie in movies:

        poster_path = movie.get("poster_path")

        if poster_path:
            return f"https://image.tmdb.org/t/p/w500{poster_path}"

    return None


# Test TMDB connection
if __name__ == "__main__":

    test_movies = [
    "Toy Story 2 (1999)",
    "Shrek (2001)",
    "Finding Nemo (2003)",
    "Inside Out (2015)"
] 

    for name in test_movies:

        poster = get_movie_poster(name)

        print(name, ":", poster)
