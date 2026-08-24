🎬 MoodFlix

AI-powered movie recommendation web application that recommends movies based on the user's mood or description.

MoodFlix is a Flask-based web application where users can describe how they feel in their own words, and the application uses AI to identify the mood and movie genre before retrieving matching movies through the OMDb API.

✨ Features

🤖 AI Mood Understanding — Uses Google Gemini to interpret natural-language mood descriptions.

🎭 Automatic Genre Detection — Converts the user's mood into a supported movie genre.

🎬 Movie Recommendations — Retrieves movie information using the OMDb API.

🖼️ Movie Posters — Displays available movie posters and filters out results without usable posters.

⭐ Ratings & Release Year — Shows movie ratings and release information.

📝 Movie Plot — Displays a short movie description.

🔐 User Authentication — Includes registration and login functionality.

🗄️ SQLite Database — Stores registered user information locally.

🛡️ API Error Handling — Handles unavailable AI/API services without completely stopping the application.

🔄 Fallback Mood Matching — Uses built-in keyword-based mood matching when the AI service cannot be reached.

⚡ Performance Optimization — Movie detail requests can be processed concurrently and repeated searches can be cached.

🌙 Dark UI — Clean dark-themed interface designed for a movie-focused experience.

🧠 How MoodFlix Works

User enters a mood
        ↓
   Gemini AI
        ↓
Mood + Genre + Search Term
        ↓
     OMDb API
        ↓
Movie details & posters
        ↓
   MoodFlix Results

Example

User input:

I am happy and want something funny

MoodFlix can identify:

Mood: Happy
Genre: Comedy

and then retrieve matching movies from OMDb.

🛠️ Tech Stack

Technology

Purpose

🐍 Python

Backend programming

🌐 Flask

Web application framework

🤖 Google Gemini API

Mood and genre understanding

🎬 OMDb API

Movie data and posters

🗄️ SQLite

User database

🎨 HTML / CSS

Frontend interface

🔑 python-dotenv

Environment variable management

🔐 Werkzeug

Password hashing

🌍 Requests

API communication

📁 Project Structure

MoodFlix/
│
├── templates/
│   ├── home.html
│   ├── login.html
│   └── register.html
│
├── app.py
├── requirements.txt
├── .gitignore
└── README.md

Files

app.py
Main Flask application containing routes, authentication, AI integration, OMDb integration, fallback logic, and movie retrieval.

templates/
Contains the HTML pages for login, registration, and the main MoodFlix recommendation page.

requirements.txt
Contains the Python dependencies required to run the application.

.env
Contains private API keys and configuration. This file should remain local and must never be uploaded to GitHub.



⚠️ Security

Never commit .env to GitHub.

The repository should contain .gitignore with:

.env
database.db
mood/
.venv/

If an API key is accidentally exposed publicly, revoke/rotate it immediately.

🚀 Installation

1. Clone the repository

git clone https://github.com/YOUR_USERNAME/MoodFlix.git

2. Open the project

cd MoodFlix

3. Create a virtual environment

Windows:

python -m venv mood

Activate it:

mood\Scripts\activate

4. Install dependencies

pip install -r requirements.txt

5. Create .env

Add your Gemini API key, OMDb API key, model name, and Flask secret key.

6. Run the application

python app.py

7. Open MoodFlix

Open your browser and visit:

http://127.0.0.1:5000

📸 Screenshots

🏠 Mood-Based Recommendation Page

The main MoodFlix page allows users to describe their mood and receive movie recommendations.



🎬 Movie Recommendations

MoodFlix displays recommended movies with posters, ratings, release years, and descriptions.



Add your screenshots to a screenshots/ folder using the filenames above, or update these paths to match your actual screenshot names.

🔐 Authentication

MoodFlix includes:

User registration

Password confirmation

Login

Password hashing using Werkzeug

SQLite-based user storage

Passwords are stored as hashes rather than plain text.

🤖 AI Recommendation Logic

The AI receives the user's natural-language mood and is instructed to return structured information containing:

{
  "mood": "happy",
  "genre": "comedy",
  "search_term": "comedy"
}

The application validates the returned genre against its supported genre list before continuing with the movie search.

Supported genres include:

Action

Adventure

Animation

Comedy

Crime

Documentary

Drama

Horror

Romance

Science Fiction

Thriller

Fantasy

🔄 Fallback System

MoodFlix is designed to remain useful when the AI API cannot be reached.

For example:

sad / lonely / upset
        ↓
      Drama

happy / funny / laugh
        ↓
      Comedy

love / romantic
        ↓
      Romance

scared / scary / horror
        ↓
      Horror

excited / action / adventure
        ↓
      Action

relax / calm / chill
        ↓
      Comedy

This means the application can still provide recommendations even when the AI service is temporarily unavailable.

⚡ Performance

The movie retrieval process was optimized to reduce unnecessary waiting.

Key optimizations include:

Concurrent movie-detail API requests

Poster validation before displaying results

Caching repeated movie searches

Shorter API timeouts

Avoiding unnecessary requests for movies without posters

These improvements help make the recommendation process faster and provide a smoother user experience.

🧪 Example Inputs

Try entering:

happy

I want something funny and lighthearted

I want a scary movie for tonight

I want an emotional romantic movie

I want an intense action movie

fast and furious

📌 Current Limitations

The current version relies on external APIs for AI processing and movie information.

Recommendations can therefore be affected by:

API availability

API rate limits

Search results returned by OMDb

Availability of movie posters

AI interpretation of the user's description

🔮 Future Improvements

Planned improvements include:

❤️ Favorite movies

🔖 Personal watchlist

⭐ User ratings

🎯 More accurate movie similarity matching

🔍 Direct movie search

🎭 Advanced genre filtering

👤 Personalized recommendations

📊 Recommendation history

🎬 Actor/director-based recommendations

📱 Improved responsive/mobile UI

☁️ Cloud deployment

🚀 Production-ready database

🧠 More advanced AI recommendation logic

🎯 Learning Outcomes

Building MoodFlix provided practical experience with:

Python application development

Flask routing and backend development

REST API integration

Gemini AI integration

Movie-data API integration

JSON processing

SQLite database operations

User authentication

Password hashing

Environment variable management

Exception handling

API fallback strategies

Performance optimization

Git and GitHub project management

👨‍💻 Developer

Abhishek Kumawat

Computer Science Engineering Student

Interested in:

Artificial Intelligence

Machine Learning

Python

Web Development

Software Development

⭐ Support

If you find this project useful or interesting, consider giving the repository a ⭐ on GitHub.

📄 License

This project is currently intended as a learning and portfolio project.