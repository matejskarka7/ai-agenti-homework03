import os
import sqlite3
import requests

from dotenv import load_dotenv
from agents import Agent, Runner, function_tool

# Načtení API klíčů
load_dotenv()

tmdb_token = os.getenv("TMDB_API_TOKEN")


# Vyhledání filmu přes TMDB
@function_tool
def search_movies(query: str) -> str:
    """Search TMDB for movies by title."""
    url = "https://api.themoviedb.org/3/search/movie"

    headers = {
        "Authorization": f"Bearer {tmdb_token}",
        "accept": "application/json"
    }

    response = requests.get(
        url,
        headers=headers,
        params={"query": query},
        timeout=10
    )

    response.raise_for_status()
    movies = response.json()["results"][:5]

    results = []

    for movie in movies:
        results.append(
            f"{movie['title']} | "
            f"release: {movie.get('release_date', 'unknown')} | "
            f"rating: {movie.get('vote_average', 'unknown')} | "
            f"id: {movie['id']}"
        )

    return "\n".join(results)


# Detail filmu podle TMDB ID
@function_tool
def get_movie_details(movie_id: int) -> str:
    """Get detailed information about a movie from TMDB using its movie ID."""
    url = f"https://api.themoviedb.org/3/movie/{movie_id}"

    headers = {
        "Authorization": f"Bearer {tmdb_token}",
        "accept": "application/json"
    }

    response = requests.get(
        url,
        headers=headers,
        timeout=10
    )

    response.raise_for_status()
    movie = response.json()

    genres = ", ".join(
        genre["name"] for genre in movie.get("genres", [])
    )

    return (
        f"Title: {movie.get('title')}\n"
        f"Release date: {movie.get('release_date')}\n"
        f"Rating: {movie.get('vote_average')}\n"
        f"Vote count: {movie.get('vote_count')}\n"
        f"Runtime: {movie.get('runtime')} minutes\n"
        f"Original language: {movie.get('original_language')}\n"
        f"Genres: {genres}\n"
        f"Overview: {movie.get('overview')}"
    )


# Načtení preferencí z databáze
@function_tool
def get_user_preferences() -> str:
    """Get the user's stored movie preferences from the local SQLite database."""
    connection = sqlite3.connect("movie_preferences.db")
    cursor = connection.cursor()

    cursor.execute(
        "SELECT preference_type, value FROM preferences"
    )

    preferences = cursor.fetchall()
    connection.close()

    results = []

    for preference_type, value in preferences:
        results.append(f"{preference_type}: {value}")

    return "\n".join(results)


# Výpočet doporučovacího skóre
@function_tool
def calculate_movie_score(
    rating: float,
    runtime: int,
    genres: str,
    original_language: str,
    favorite_genres: str,
    preferred_language: str,
    minimum_rating: float,
    maximum_runtime: int,
    avoid_genre: str
) -> str:
    """Calculate a recommendation score from 0 to 100."""

    score = min(max(rating, 0), 10) * 4
    reasons = [f"TMDB rating: {score:.1f}/40 points"]

    movie_genres = {
        genre.strip().lower()
        for genre in genres.split(",")
    }

    favorites = {
        genre.strip().lower()
        for genre in favorite_genres.split(",")
    }

    if movie_genres.intersection(favorites):
        score += 25
        reasons.append("Favorite genre match: +25")

    language = original_language.strip().lower()
    preferred = preferred_language.strip().lower()

    if language == "en":
        language = "english"

    if language == preferred:
        score += 15
        reasons.append("Preferred language: +15")

    if rating >= minimum_rating:
        score += 10
        reasons.append("Minimum rating reached: +10")

    if runtime <= maximum_runtime:
        score += 10
        reasons.append("Runtime within preference: +10")

    if avoid_genre.strip().lower() in movie_genres:
        score -= 40
        reasons.append("Avoided genre: -40")

    score = max(0, min(score, 100))

    return (
        f"Recommendation score: {score:.1f}/100\n"
        + "\n".join(reasons)
    )


# Vytvoření agenta
agent = Agent(
    name="Movie Recommendation Agent",
    instructions=(
        "You are a movie recommendation assistant. "
        "Answer briefly in English. "
        "Use search_movies to search for movies and obtain their TMDB IDs. "
        "Use get_movie_details to get detailed information about a movie. "
        "Use get_user_preferences for personalized recommendations. "
        "For personalized recommendations, use calculate_movie_score after "
        "getting both the movie details and the stored user preferences. "
        "When passing favorite genres to calculate_movie_score, combine them "
        "into a comma-separated string. "
        "Use tools instead of inventing movie information, preferences, "
        "or recommendation scores."
    ),
    tools=[
        search_movies,
        get_movie_details,
        get_user_preferences,
        calculate_movie_score
    ]
)


# Spuštění agenta
user_input = input("Ask me about movies: ")

result = Runner.run_sync(agent, user_input)

print("\nAgent:", result.final_output)