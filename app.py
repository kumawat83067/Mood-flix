import json
import os
import sqlite3
from pathlib import Path

import requests
from dotenv import load_dotenv
from flask import Flask, flash, redirect, render_template, request, url_for
from werkzeug.security import check_password_hash, generate_password_hash


PROJECT_FOLDER = Path(__file__).resolve().parent
load_dotenv(PROJECT_FOLDER / ".env", override=True)

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "change-this-secret-key")
DATABASE_FILE = PROJECT_FOLDER / "database.db"


GENRE_IDS = {
    "action": 28, "adventure": 12, "animation": 16, "comedy": 35,
    "crime": 80, "documentary": 99, "drama": 18, "horror": 27,
    "romance": 10749, "science fiction": 878, "thriller": 53, "fantasy": 14,
}


def connect_database():
    """Open the local SQLite database file."""
    connection = sqlite3.connect(DATABASE_FILE)
    connection.row_factory = sqlite3.Row
    return connection


def create_users_table():
    """Create database.db and the users table automatically on first run."""
    connection = connect_database()
    connection.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            password TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    connection.commit()
    connection.close()


def get_mood_and_genre(mood_text):
    """Ask gemini to turn any user mood sentence into a movie search phrase."""
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise ValueError("Missing GROQ_API_KEY")

    prompt = (
        "Return only JSON with three lowercase keys: mood, genre and search_term. "
        "Genre must be one of: action, adventure, animation, comedy, crime, "
        "documentary, drama, horror, romance, science fiction, thriller, fantasy. "
        "search_term must be one or two simple English words that can be used to search "
        "for matching movie titles, such as comedy, romance, action, horror or fantasy. "
        f"User mood: {mood_text}"
    )
    
    model = os.getenv("GEMINI_MODEL", "gemini-3.6-flash")
    response = requests.post(
        f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
        headers={
            "x-goog-api-key": api_key,
            "Content-Type": "application/json"
        },
        json={
            "contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {
                "temperature": 0.1,
                "responseMimeType": "application/json"
            }
        },
        timeout=20,
)
    response.raise_for_status()

    answer = response.json()["candidates"][0]["content"]["parts"][0]["text"].strip()
    answer = answer.replace("```json", "").replace("```", "").strip()
    result = json.loads(answer)
    mood = result.get("mood", "").lower().strip()
    genre = result.get("genre", "").lower().strip()
    search_term = result.get("search_term", "").strip()
    if not mood or genre not in GENRE_IDS or not search_term:
        raise ValueError("Groq returned an invalid genre")
    return mood, genre, search_term


def get_fallback_recommendation(mood_text):
    """Keep the app useful when Groq is unavailable or its key is not configured."""
    text = mood_text.lower()

   
    if any(word in text for word in ["sad", "cry", "lonely", "upset", "bad day"]):
        return "sad", "drama", "drama"
    if any(word in text for word in ["happy", "funny", "laugh", "comedy", "smile"]):
        return "happy", "comedy", "comedy"
    if any(word in text for word in ["love", "romantic", "romance", "date"]):
        return "romantic", "romance", "romance"
    if any(word in text for word in ["scared", "scary", "fear", "horror"]):
        return "scared", "horror", "horror"
    if any(word in text for word in ["excited", "action", "adventure", "thrill"]):
        return "excited", "action", "action"
    if any(word in text for word in ["relax", "calm", "chill", "stress"]):
        return "calm", "comedy", "comedy"
    return "your mood", "drama", "drama"


def get_movies_from_omdb(search_term):
    """Search OMDb and get details for up to six matching movies."""
    api_key = os.getenv("OMDB_API_KEY")
    if not api_key:
        raise ValueError("Missing OMDB_API_KEY")

    response = requests.get(
        "https://www.omdbapi.com/",
        params={
            "apikey": api_key,
            "s": search_term,
            "type": "movie",
        },
        timeout=20,
    )
    response.raise_for_status()
    search_results = response.json()
    if search_results.get("Response") != "True":
        raise ValueError(search_results.get("Error", "OMDb search failed"))

    movies = []
    for item in search_results.get("Search", [])[:6]:
        detail_response = requests.get(
            "https://www.omdbapi.com/",
            params={"apikey": api_key, "i": item["imdbID"], "plot": "short"},
            timeout=20,
        )
        detail_response.raise_for_status()
        movie = detail_response.json()
        if movie.get("Response") == "True":
            movies.append(movie)
    return movies


@app.route("/")
def index():
    return redirect(url_for("login"))


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")

        if not all([name, email, password, confirm_password]):
            flash("Please fill in every field.", "error")
        elif password != confirm_password:
            flash("Passwords do not match.", "error")
        else:
            connection = None
            try:
                connection = connect_database()
                cursor = connection.cursor()
                cursor.execute("SELECT id FROM users WHERE email = ?", (email,))
                if cursor.fetchone():
                    flash("This email is already registered.", "error")
                else:
                    password_hash = generate_password_hash(password)
                    cursor.execute(
                        "INSERT INTO users (name, email, password) VALUES (?, ?, ?)",
                        (name, email, password_hash),
                    )
                    connection.commit()
                    flash("Registration successful. Please log in.", "success")
                    return redirect(url_for("login"))
            except sqlite3.Error:
                flash("Database error. Please restart the application.", "error")
            finally:
                if connection:
                    connection.close()
    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        connection = None
        try:
            connection = connect_database()
            cursor = connection.cursor()
            cursor.execute("SELECT * FROM users WHERE email = ?", (email,))
            user = cursor.fetchone()
            if user and check_password_hash(user["password"], password):
                return redirect(url_for("home", name=user["name"]))
            flash("Invalid email or password.", "error")
        except sqlite3.Error:
            flash("Database error. Please restart the application.", "error")
        finally:
            if connection:
                connection.close()
    return render_template("login.html")


@app.route("/home", methods=["GET", "POST"])
def home():
    name = request.form.get("name") or request.args.get("name") or "Movie Lover"
    mood_text = request.form.get("mood_text", "").strip()
    movies = []
    mood = ""
    genre = ""
    search_term = ""

    if request.method == "POST":
        if not mood_text:
            flash("Please tell us how you're feeling.", "error")
        else:
            try:
                mood, genre, search_term = get_mood_and_genre(mood_text)
            except requests.HTTPError as error:
                status = error.response.status_code
                try:
                    detail = error.response.json().get("error", {}).get("message", "")
                except ValueError:
                    detail = ""
                message = f"Groq API rejected the request (HTTP {status})"
                if detail:
                    message += f": {detail}"
                flash(message, "error")
                mood, genre, search_term = get_fallback_recommendation(mood_text)
                flash("MoodFlix used built-in mood matching for this request.", "success")
            except ValueError as error:
                flash(f"Groq setup error: {error}", "error")
                mood, genre, search_term = get_fallback_recommendation(mood_text)
                flash("MoodFlix used built-in mood matching for this request.", "success")
            except (requests.RequestException, KeyError, json.JSONDecodeError):
                # Do not stop the project just because Groq is unavailable.
                mood, genre, search_term = get_fallback_recommendation(mood_text)
                flash("Groq could not be reached, so MoodFlix used built-in mood matching.", "success")

            try:
                movies = get_movies_from_omdb(search_term)
                if not movies:
                    flash("No matching movies were found. Please try a different description.", "error")
            except requests.HTTPError as error:
                flash(f"OMDb API error (HTTP {error.response.status_code}). Check OMDB_API_KEY.", "error")
            except ValueError as error:
                # OMDb gives clear messages such as "Invalid API key!".
                flash(f"OMDb error: {error}", "error")
            except requests.RequestException:
                flash("Could not reach OMDb. Check your internet connection and try again.", "error")

    return render_template(
        "home.html",
        name=name,
        movies=movies,
        mood=mood,
        genre=genre,
        search_term=search_term,
        mood_text=mood_text,
    )


@app.route("/logout")
def logout():
    return redirect(url_for("login"))


if __name__ == "__main__":
    create_users_table()
    app.run(debug=True)
