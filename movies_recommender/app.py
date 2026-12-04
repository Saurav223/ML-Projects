import os
import pickle
import pandas as pd
import streamlit as st

# Base directory where app.py lives
BASE_DIR = os.path.dirname(os.path.abspath(__file__))


@st.cache_data
def load_data():
    # Load directly from the project folder using the exact file names
    movies_path = os.path.join(BASE_DIR, 'movies_dict.pkl')
    similarity_path = os.path.join(BASE_DIR, 'similarity.pkl')

    data = pickle.load(open(movies_path, 'rb'))
    movies = pd.DataFrame(data) if isinstance(data, dict) else data

    similarity = pickle.load(open(similarity_path, 'rb'))

    return movies, similarity


movies, similarity = load_data()


def fetch_poster(movie_id):
    url = f"https://api.themoviedb.org/3/movie/{movie_id}?api_key=8265bd1679663a7ea12ac168da84d2e8&language=en-US"
    try:
        response = requests.get(url, timeout=5)
        response.raise_for_status()
        data = response.json()
        poster_path = data.get("poster_path")
        if poster_path:
            return f"https://image.tmdb.org/t/p/w500/{poster_path}"
    except Exception:
        pass

    # Fallback placeholder image when poster is unavailable or API request fails
    return "https://via.placeholder.com/500x750?text=No+Poster"


def recommend(movie):
    movie_index = movies[movies["title"] == movie].index[0]
    distances = sorted(list(enumerate(similarity[movie_index])), reverse=True, key=lambda x: x[1])

    recommended_names = []
    recommended_posters = []

    # Get the top 5 closest matches, skipping index 0 (the movie itself)
    for i in distances[1:6]:
        movie_id = movies.iloc[i[0]].movie_id
        recommended_names.append(movies.iloc[i[0]].title)
        recommended_posters.append(fetch_poster(movie_id))

    return recommended_names, recommended_posters


# --- User Interface ---
st.title("Movie Recommender System")

selected_movie = st.selectbox(
    "Type or select a movie from the dropdown:",
    movies["title"].values
)

if st.button("Show Recommendations"):
    names, posters = recommend(selected_movie)
    cols = st.columns(5)
    for col, name, poster in zip(cols, names, posters):
        with col:
            st.text(name)
            st.image(poster)