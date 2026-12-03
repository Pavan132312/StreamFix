
import os
from functools import lru_cache
from concurrent.futures import ThreadPoolExecutor

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from flask import Flask, render_template, request, jsonify
from dotenv import load_dotenv

from recommender import recommend_movies
from tmdb import get_movie_poster


# ========================================
# CONFIGURATION
# ========================================

load_dotenv()

app = Flask(__name__)

TMDB_API_KEY = os.getenv("TMDB_API_KEY")
TMDB_BASE_URL = "https://api.themoviedb.org/3"

INDIAN_LANGUAGES = {
    "hi", "kn", "ta", "te",
    "ml", "bn", "mr", "pa"
}

MOVIE_ALIASES = {
    "kgf": "K.G.F: Chapter 2",
    "kgf telugu": "K.G.F: Chapter 2",
    "kgf chapter 2": "K.G.F: Chapter 2",
    "kgf 2": "K.G.F: Chapter 2",
    "kgf chapter 1": "K.G.F: Chapter 1",
    "kgf 1": "K.G.F: Chapter 1"
}


# ========================================
# TMDB SESSION WITH AUTOMATIC RETRIES
# ========================================

tmdb_session = requests.Session()

retry_strategy = Retry(
    total=4,
    connect=4,
    read=3,
    status=3,
    backoff_factor=1,
    status_forcelist=[429, 500, 502, 503, 504],
    allowed_methods=frozenset(["GET"]),
    respect_retry_after_header=True
)

adapter = HTTPAdapter(
    max_retries=retry_strategy,
    pool_connections=10,
    pool_maxsize=10
)

tmdb_session.mount("https://", adapter)
tmdb_session.mount("http://", adapter)


# ========================================
# ERROR LOGGING
# ========================================

def log_api_error(label, error):

    status = getattr(
        getattr(error, "response", None),
        "status_code",
        None
    )

    # Do not print the full exception because
    # request URLs may contain the TMDB API key.

    app.logger.error(
        "%s | Error type: %s | HTTP status: %s",
        label,
        type(error).__name__,
        status if status is not None else "N/A"
    )


# ========================================
# TMDB API HELPER
# ========================================

def tmdb_get(endpoint, params=None):

    if not TMDB_API_KEY:
        raise RuntimeError("TMDB API key is missing")

    url = f"{TMDB_BASE_URL}/{endpoint.lstrip('/')}"

    api_params = {
        "language": "en-US"
    }

    if params:
        api_params.update(params)

    # Keep the API key controlled by the environment.

    api_params["api_key"] = TMDB_API_KEY

    response = tmdb_session.get(
        url,
        params=api_params,
        timeout=(10, 30)
    )

    response.raise_for_status()

    return response.json()


# ========================================
# MOVIE GENRE LOOKUP
# ========================================

@lru_cache(maxsize=1)
def get_genre_map():

    data = tmdb_get("genre/movie/list")

    return {
        genre["id"]: genre["name"]
        for genre in data.get("genres", [])
    }


def format_movie_genres(movie, genre_map):

    genre_ids = movie.get("genre_ids", [])

    names = [
        genre_map[genre_id]
        for genre_id in genre_ids
        if genre_id in genre_map
    ]

    return ", ".join(names) if names else "Movie"


# ========================================
# HOMEPAGE
# ========================================

@app.route("/")
def home():

    return render_template("index.html")


# ========================================
# TRENDING MOVIES
# ========================================

@app.route("/api/trending")
def trending():

    try:

        data = tmdb_get("trending/movie/week")

        return jsonify(data.get("results", []))

    except Exception as error:

        log_api_error("Trending movies", error)

        return jsonify({
            "error": "Unable to load trending movies"
        }), 503


# ========================================
# SEARCH MOVIES
# ========================================

@app.route("/api/search")
def search():

    movie_name = request.args.get(
        "query", ""
    ).strip()

    if not movie_name:
        return jsonify({
            "error": "Enter a movie name"
        }), 400

    if len(movie_name) > 150:
        return jsonify({
            "error": "Search query is too long"
        }), 400

    try:

        data = tmdb_get("search/movie", {
            "query": movie_name,
            "include_adult": False,
            "region": "IN"
        })

        return jsonify(data.get("results", []))

    except Exception as error:

        log_api_error("Movie search", error)

        return jsonify({
            "error": "Movie search is temporarily unavailable"
        }), 503


# ========================================
# MOVIE DETAILS
# ========================================

@app.route("/api/movie/<int:movie_id>")
def movie_details(movie_id):

    if movie_id <= 0:
        return jsonify({
            "error": "Invalid movie ID"
        }), 400

    try:

        data = tmdb_get(
            f"movie/{movie_id}",
            {
                "append_to_response": "credits,videos"
            }
        )

        return jsonify(data)

    except Exception as error:

        log_api_error("Movie details", error)

        return jsonify({
            "error": "Unable to load movie details"
        }), 503


# ========================================
# MOVIE GENRES
# ========================================

@app.route("/api/genres")
def genres():

    try:

        data = tmdb_get("genre/movie/list")

        return jsonify(data.get("genres", []))

    except Exception as error:

        log_api_error("Movie genres", error)

        return jsonify({
            "error": "Unable to load genres"
        }), 503


# ========================================
# TMDB RECOMMENDATION ENGINE
# ========================================

@lru_cache(maxsize=100)
def recommend_from_tmdb(movie_name, top_n=10):

    # Normalize common movie title variations.

    normalized_name = movie_name.strip()

    search_term = MOVIE_ALIASES.get(
        normalized_name.lower(),
        normalized_name
    )

    # Search for the entered movie.

    search_data = tmdb_get("search/movie", {
        "query": search_term,
        "include_adult": False,
        "region": "IN"
    })

    search_results = search_data.get("results", [])

    if not search_results:
        return None

    selected_movie = search_results[0]

    movie_id = selected_movie["id"]

    # Get the selected movie's details.

    details = tmdb_get(f"movie/{movie_id}")

    language = details.get(
        "original_language", ""
    )

    genre_map = get_genre_map()

    recommendations = []

    # ------------------------------------
    # INDIAN MOVIE RECOMMENDATIONS
    # ------------------------------------

    if language in INDIAN_LANGUAGES:

        genre_ids = [
            str(genre["id"])
            for genre in details.get("genres", [])
        ]

        params = {
            "with_origin_country": "IN",
            "sort_by": "popularity.desc",
            "region": "IN",
            "include_adult": False
        }

        if genre_ids:
            params["with_genres"] = ",".join(genre_ids)

        # First search in the same language.

        params["with_original_language"] = language

        data = tmdb_get("discover/movie", params)

        recommendations = data.get("results", [])

        # Broaden to other Indian languages if necessary.

        if len(recommendations) < 5:

            params.pop("with_original_language", None)

            data = tmdb_get("discover/movie", params)

            recommendations = data.get("results", [])

    # ------------------------------------
    # INTERNATIONAL RECOMMENDATIONS
    # ------------------------------------

    else:

        data = tmdb_get(
            f"movie/{movie_id}/recommendations"
        )

        recommendations = data.get("results", [])

        # Fallback to similar movies.

        if not recommendations:

            data = tmdb_get(
                f"movie/{movie_id}/similar"
            )

            recommendations = data.get("results", [])

    # ------------------------------------
    # FINAL FALLBACK
    # ------------------------------------

    if not recommendations:

        data = tmdb_get(
            f"movie/{movie_id}/recommendations"
        )

        recommendations = data.get("results", [])

    # ------------------------------------
    # FORMAT RESULTS
    # ------------------------------------

    formatted_movies = []

    seen_ids = set()

    for movie in recommendations:

        recommendation_id = movie.get("id")

        if not recommendation_id:
            continue

        if recommendation_id == movie_id:
            continue

        if recommendation_id in seen_ids:
            continue

        seen_ids.add(recommendation_id)

        formatted_movies.append({

            "id": recommendation_id,

            "title": movie.get(
                "title", "Unknown"
            ),

            "genres": format_movie_genres(
                movie, genre_map
            ),

            "poster_path": movie.get(
                "poster_path"
            ),

            "vote_average": movie.get(
                "vote_average", 0
            ),

            "average_rating": movie.get(
                "vote_average", 0
            ),

            "rating_count": movie.get(
                "vote_count", 0
            ),

            "release_date": movie.get(
                "release_date", ""
            ),

            "original_language": movie.get(
                "original_language", ""
            )
        })

        if len(formatted_movies) >= top_n:
            break

    return formatted_movies


# ========================================
# MOVIE POSTER HELPER
# ========================================

def fetch_poster(movie):

    try:

        movie["poster_url"] = get_movie_poster(
            movie["title"]
        )

    except Exception as error:

        log_api_error("Movie poster", error)

        movie["poster_url"] = None

    return movie


# ========================================
# HYBRID RECOMMENDATION ENGINE
# ========================================

@app.route("/recommend", methods=["POST"])
def recommend():

    data = request.get_json(silent=True) or {}

    movie_name = data.get("movie", "")

    if not isinstance(movie_name, str):

        return jsonify({
            "error": "Please enter a valid movie name"
        }), 400

    movie_name = movie_name.strip()

    if not movie_name:

        return jsonify({
            "error": "Please enter a movie name"
        }), 400

    if len(movie_name) > 150:

        return jsonify({
            "error": "Movie name is too long"
        }), 400

    try:

        # 1. Try MovieLens first.

        recommendations = recommend_movies(movie_name)

        if (
            recommendations is not None
            and not recommendations.empty
        ):

            result = recommendations.to_dict(
                orient="records"
            )

            # Fetch posters concurrently.

            if result:

                with ThreadPoolExecutor(
                    max_workers=min(5, len(result))
                ) as executor:

                    result = list(
                        executor.map(fetch_poster, result)
                    )

            app.logger.info(
                "MovieLens returned %s recommendations",
                len(result)
            )

            return jsonify(result)

        # 2. MovieLens did not find the movie.
        # Use TMDB as the fallback.

        app.logger.info(
            "MovieLens did not find: %s",
            movie_name
        )

        result = recommend_from_tmdb(movie_name)

        if not result:

            return jsonify({
                "error": "No recommendations found. Try another movie."
            }), 404

        app.logger.info(
            "TMDB returned %s recommendations",
            len(result)
        )

        return jsonify(result)

    except Exception as error:

        log_api_error("Movie recommendations", error)

        return jsonify({
            "error": "Unable to generate recommendations right now."
        }), 503


# ========================================
# INDIAN CINEMA
# ========================================

@app.route("/api/indian")
def indian_movies():

    language = request.args.get(
        "language", "all"
    ).strip().lower()

    if language != "all" and language not in INDIAN_LANGUAGES:

        return jsonify({
            "error": "Unsupported language"
        }), 400

    page = request.args.get(
        "page", 1, type=int
    )

    if page is None or page < 1 or page > 500:

        return jsonify({
            "error": "Page must be between 1 and 500"
        }), 400

    params = {
        "with_origin_country": "IN",
        "sort_by": "popularity.desc",
        "include_adult": False,
        "page": page,
        "region": "IN"
    }

    if language != "all":

        params["with_original_language"] = language

    try:

        data = tmdb_get(
            "discover/movie",
            params
        )

        return jsonify(data.get("results", []))

    except Exception as error:

        log_api_error("Indian movies", error)

        return jsonify({
            "error": "Unable to load Indian movies"
        }), 503


# ========================================
# START FLASK
# ========================================

if __name__ == "__main__":

    app.run(
        host="0.0.0.0",
        port=5000,
        debug=True
    )
