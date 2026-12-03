# StreamFix – Movie Recommendation System

🚀 **Live Website:** https://streamfix-zpsp.onrender.com

💻 **GitHub Repository:** https://github.com/Pavan132312/StreamFix



# 🎬 StreamFix – Movie Discovery & Recommendation System

StreamFix is a movie discovery and recommendation web application built with Python, Flask, JavaScript, HTML, and CSS.

It helps users explore trending movies, discover Indian cinema across multiple languages, search for movies, and receive movie recommendations.

## ✨ Features

- **Movie Recommendations:** Get movie suggestions based on a movie title.
- **Hybrid Recommendation System:** Combines MovieLens data with TMDB recommendations.
- **Trending Movies:** Explore currently trending movies.
- **Indian Cinema:** Discover movies from different Indian film industries.
- **Multi-language Discovery:** Hindi, Kannada, Tamil, Telugu, Malayalam, Bengali, Marathi, and Punjabi.
- **Movie Search:** Search for movies by title.
- **Movie Details:** View movie information, ratings, posters, and cast details.
- **Watchlist:** Save movies to watch later.
- **Favourites:** Keep track of favourite movies.
- **Recently Viewed:** Access previously viewed movies.

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| Flask | Web application framework |
| Pandas | Data processing |
| NumPy | Numerical operations |
| Scikit-learn | Similarity calculations |
| HTML5 | Page structure |
| CSS3 | Styling and responsive design |
| JavaScript | Frontend functionality |
| TMDB API | Movie information and posters |
| MovieLens | Recommendation dataset |

## 🧠 Recommendation System

StreamFix uses a hybrid recommendation approach:

1. Searches the MovieLens dataset for the entered movie.
2. Generates recommendations using genre similarity and rating-based scoring.
3. Uses TMDB as a fallback when a movie is not available in MovieLens.
4. Retrieves movie information and posters from TMDB.

## 📁 Project Structure

```text
Movie-Recommendation-System/
│
├── dataset/
│   ├── movies.csv
│   ├── ratings.csv
│   ├── tags.csv
│   └── links.csv
│
├── templates/
│   └── index.html
│
├── static/
│   ├── style.css
│   └── script.js
│
├── .env
├── .gitignore
├── app.py
├── recommender.py
├── improved_recommender.py
├── tmdb.py
├── train.py
├── requirements.txt
└── README.md
```

## ⚙️ Installation and Setup

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd Movie-Recommendation-System
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

### 3. Activate the virtual environment

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure the TMDB API key

Create a `.env` file in the project root:

```env
TMDB_API_KEY=your_tmdb_api_key
```

Get an API key from the [TMDB developer website](https://www.themoviedb.org/settings/api).

**Never upload your actual API key to GitHub.**

### 6. Run the application

```bash
python app.py
```

Open your browser:

```text
http://127.0.0.1:5000/
```

## 📊 Dataset

The recommendation system uses the MovieLens dataset.

Movie discovery and additional movie information are powered by the TMDB API.

## 🔮 Future Improvements

- User accounts and authentication.
- Personalized recommendations based on user preferences.
- Advanced filtering and sorting.
- Improved recommendation algorithms.
- Cloud deployment.
- Persistent watchlists using a database.

## 👨‍💻 Author

Developed as a Movie Recommendation System project using Python and web technologies.

## 📄 License

This project is intended for educational and portfolio purposes.