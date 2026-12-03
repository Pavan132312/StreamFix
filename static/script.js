
/* ========================================
   STREAMFIX - OPTIMIZED FRONTEND JAVASCRIPT
======================================== */

console.log("StreamFix JavaScript loaded!");


// ========================================
// API ENDPOINTS
// ========================================

const API = {
    trending: "/api/trending",
    search: "/api/search",
    indian: "/api/indian",
    recommend: "/recommend",
    movie: "/api/movie/"
};


// ========================================
// LOCAL STORAGE
// ========================================

const STORAGE = {
    watchlist: "streamfix_watchlist",
    favorites: "streamfix_favorites",
    recent: "streamfix_recent"
};


// ========================================
// REQUEST TRACKING
// ========================================

const activeRequests = {};

function startRequest(name) {
    activeRequests[name] = (activeRequests[name] || 0) + 1;
    return activeRequests[name];
}

function isLatestRequest(name, requestId) {
    return activeRequests[name] === requestId;
}


// ========================================
// DOM HELPERS
// ========================================

function getElement(id) {
    return document.getElementById(id);
}

function setLoading(container, loading) {
    if (container) {
        container.setAttribute("aria-busy", String(loading));
    }
}


// ========================================
// API RESPONSE HELPER
// ========================================

async function fetchJSON(url, options = {}) {

    const response = await fetch(url, options);

    let data;

    try {
        data = await response.json();
    } catch {
        throw new Error("The server returned an invalid response.");
    }

    if (!response.ok) {
        throw new Error(
            data?.error || `Request failed (${response.status})`
        );
    }

    return data;
}


// ========================================
// MOVIE IMAGE
// ========================================

const FALLBACK_POSTER =
    "https://placehold.co/300x450/14283c/ffffff?text=No+Poster";

function getPoster(path) {

    if (!path || typeof path !== "string") {
        return FALLBACK_POSTER;
    }

    if (path.startsWith("https://") || path.startsWith("http://")) {
        return path;
    }

    if (!path.startsWith("/")) {
        return FALLBACK_POSTER;
    }

    return `https://image.tmdb.org/t/p/w500${path}`;
}


// ========================================
// LOCAL STORAGE HELPERS
// ========================================

function getStoredMovies(key) {

    try {
        const stored = JSON.parse(localStorage.getItem(key));

        return Array.isArray(stored) ? stored : [];

    } catch (error) {

        console.warn("Unable to read saved movies:", error);

        return [];
    }
}


function saveStoredMovies(key, movies) {

    try {

        localStorage.setItem(key, JSON.stringify(movies));

        return true;

    } catch (error) {

        console.error("Unable to save movies:", error);

        alert("Unable to save your movies. Check your browser storage.");

        return false;
    }
}


function getMovieKey(movie) {

    if (movie.id !== undefined && movie.id !== null) {
        return "id:" + movie.id;
    }

    const title = (movie.title || movie.name || "")
        .trim()
        .toLowerCase();

    return "title:" + title;
}


function toggleStoredMovie(key, movie) {

    const movies = getStoredMovies(key);
    const movieKey = getMovieKey(movie);

    const exists = movies.some(
        item => getMovieKey(item) === movieKey
    );

    const updated = exists
        ? movies.filter(item => getMovieKey(item) !== movieKey)
        : [...movies, movie];

    if (!saveStoredMovies(key, updated)) {
        return null;
    }

    return !exists;
}


// ========================================
// UPDATE ALL VISIBLE MOVIE BUTTONS
// ========================================

function updateMovieActionButtons(movie) {

    const movieKey = getMovieKey(movie);

    const isInWatchlist = getStoredMovies(STORAGE.watchlist)
        .some(item => getMovieKey(item) === movieKey);

    const isFavorite = getStoredMovies(STORAGE.favorites)
        .some(item => getMovieKey(item) === movieKey);

    document.querySelectorAll(".movie-card").forEach(card => {

        if (card.dataset.movieKey !== movieKey) {
            return;
        }

        const watchButton = card.querySelector(
            '[data-action="watchlist"]'
        );

        const favoriteButton = card.querySelector(
            '[data-action="favorite"]'
        );

        if (watchButton) {

            watchButton.textContent = isInWatchlist ? "✓" : "＋";

            watchButton.title = isInWatchlist
                ? "Remove from watchlist"
                : "Add to watchlist";

            watchButton.setAttribute(
                "aria-label",
                watchButton.title
            );
        }

        if (favoriteButton) {

            favoriteButton.textContent = isFavorite ? "♥" : "♡";

            favoriteButton.title = isFavorite
                ? "Remove from favourites"
                : "Add to favourites";

            favoriteButton.setAttribute(
                "aria-label",
                favoriteButton.title
            );
        }
    });
}


// ========================================
// MOVIE CARD CREATION
// ========================================

function createMovieCard(movie, source = "tmdb") {

    const card = document.createElement("article");

    card.className = "movie-card";

    card.dataset.movieKey = getMovieKey(movie);


    // Poster

    const poster = document.createElement("img");

    poster.className = "movie-poster";

    poster.src = getPoster(
        movie.poster_path || movie.poster_url
    );

    poster.alt = `${movie.title || movie.name || "Movie"} poster`;

    poster.loading = "lazy";

    poster.decoding = "async";

    poster.onerror = () => {

        poster.onerror = null;

        poster.src = FALLBACK_POSTER;
    };


    // Content

    const content = document.createElement("div");

    content.className = "movie-card-content";


    // Title

    const title = document.createElement("h3");

    title.textContent =
        movie.title || movie.name || "Unknown Movie";


    // Rating

    const rating = document.createElement("p");

    rating.className = "movie-rating";

    const ratingValue =
        movie.vote_average ?? movie.average_rating;

    rating.textContent =
        ratingValue !== undefined &&
        ratingValue !== null &&
        ratingValue !== ""
            ? `⭐ ${Number(ratingValue).toFixed(1)} / 10`
            : "⭐ Not rated";


    // Release year

    const year = document.createElement("p");

    const releaseDate = movie.release_date || "";

    year.textContent = releaseDate
        ? `Release: ${String(releaseDate).substring(0, 4)}`
        : "";


    // Action buttons

    const actions = document.createElement("div");

    actions.className = "movie-actions";


    const movieKey = getMovieKey(movie);

    const isInWatchlist = getStoredMovies(STORAGE.watchlist)
        .some(item => getMovieKey(item) === movieKey);

    const isFavorite = getStoredMovies(STORAGE.favorites)
        .some(item => getMovieKey(item) === movieKey);


    // Watchlist button

    const watchButton = document.createElement("button");

    watchButton.type = "button";

    watchButton.dataset.action = "watchlist";

    watchButton.textContent = isInWatchlist ? "✓" : "＋";

    watchButton.title = isInWatchlist
        ? "Remove from watchlist"
        : "Add to watchlist";

    watchButton.setAttribute("aria-label", watchButton.title);


    // Favourite button

    const favoriteButton = document.createElement("button");

    favoriteButton.type = "button";

    favoriteButton.dataset.action = "favorite";

    favoriteButton.textContent = isFavorite ? "♥" : "♡";

    favoriteButton.title = isFavorite
        ? "Remove from favourites"
        : "Add to favourites";

    favoriteButton.setAttribute("aria-label", favoriteButton.title);


    // Watchlist click

    watchButton.addEventListener("click", event => {

        event.stopPropagation();

        const result = toggleStoredMovie(
            STORAGE.watchlist,
            movie
        );

        if (result === null) return;

        updateMovieActionButtons(movie);

        renderLibrary();
    });


    // Favourite click

    favoriteButton.addEventListener("click", event => {

        event.stopPropagation();

        const result = toggleStoredMovie(
            STORAGE.favorites,
            movie
        );

        if (result === null) return;

        updateMovieActionButtons(movie);

        renderLibrary();
    });


    // Assemble card

    actions.append(watchButton, favoriteButton);

    content.append(title, rating, year, actions);

    card.append(poster, content);


    // Movie details

    card.addEventListener("click", () => {

        if (source === "recommendation") {
            return;
        }

        if (movie.id !== undefined && movie.id !== null) {
            openMovieDetails(movie.id);
        }
    });

    return card;
}


// ========================================
// DISPLAY MOVIES
// ========================================

function displayMovies(containerId, movies, source = "tmdb") {

    const container = getElement(containerId);

    if (!container) return;

    container.innerHTML = "";

    if (!Array.isArray(movies) || movies.length === 0) {

        const empty = document.createElement("p");

        empty.className = "empty-message";

        empty.textContent = "No movies found.";

        container.appendChild(empty);

        return;
    }

    const fragment = document.createDocumentFragment();

    movies.forEach(movie => {

        fragment.appendChild(
            createMovieCard(movie, source)
        );
    });

    container.appendChild(fragment);
}


// ========================================
// LOAD TRENDING MOVIES
// ========================================

async function loadTrendingMovies() {

    const container = getElement("trendingMovies");

    if (!container) return;

    const requestId = startRequest("trending");

    container.innerHTML =
        '<p class="empty-message">Loading trending movies...</p>';

    setLoading(container, true);

    try {

        const movies = await fetchJSON(API.trending);

        if (!isLatestRequest("trending", requestId)) return;

        displayMovies("trendingMovies", movies);

    } catch (error) {

        if (!isLatestRequest("trending", requestId)) return;

        console.error("Trending error:", error);

        container.innerHTML =
            '<p class="error-message">Unable to load trending movies. Please try again.</p>';

    } finally {

        if (isLatestRequest("trending", requestId)) {
            setLoading(container, false);
        }
    }
}


// ========================================
// SEARCH MOVIES
// ========================================

async function searchMovies() {

    const searchInput = getElement("searchInput");

    if (!searchInput) return;

    const query = searchInput.value.trim();

    if (!query) {

        alert("Please enter a movie name.");

        searchInput.focus();

        return;
    }

    showPage("search-page");

    const container = getElement("searchResults");

    if (!container) return;

    const requestId = startRequest("search");

    container.innerHTML =
        '<p class="empty-message">Searching movies...</p>';

    setLoading(container, true);

    try {

        const movies = await fetchJSON(
            `${API.search}?query=${encodeURIComponent(query)}`
        );

        if (!isLatestRequest("search", requestId)) return;

        displayMovies("searchResults", movies);

    } catch (error) {

        if (!isLatestRequest("search", requestId)) return;

        console.error("Search error:", error);

        container.innerHTML =
            '<p class="error-message">Movie search is temporarily unavailable. Please try again.</p>';

    } finally {

        if (isLatestRequest("search", requestId)) {
            setLoading(container, false);
        }
    }
}


// ========================================
// INDIAN CINEMA
// ========================================

async function loadIndianMovies(language = "all") {

    const container = getElement("indianMovies");

    if (!container) return;

    const requestId = startRequest("indian");

    container.innerHTML =
        '<p class="empty-message">Loading Indian movies...</p>';

    setLoading(container, true);

    try {

        const query = language === "all"
            ? ""
            : `?language=${encodeURIComponent(language)}`;

        const movies = await fetchJSON(API.indian + query);

        if (!isLatestRequest("indian", requestId)) return;

        displayMovies("indianMovies", movies);

    } catch (error) {

        if (!isLatestRequest("indian", requestId)) return;

        console.error("Indian movies error:", error);

        container.innerHTML =
            '<p class="error-message">Indian cinema browsing is temporarily unavailable. Please try again.</p>';

    } finally {

        if (isLatestRequest("indian", requestId)) {
            setLoading(container, false);
        }
    }
}


// ========================================
// RECOMMENDATION ENGINE
// ========================================

async function getRecommendations() {

    const movieInput = getElement("movieInput");

    const results = getElement("results");

    const button = getElement("recommendButton");

    if (!movieInput || !results) return;

    const movieName = movieInput.value.trim();

    if (!movieName) {

        alert("Please enter a movie name or genre.");

        movieInput.focus();

        return;
    }

    const requestId = startRequest("recommend");

    const originalButtonText = button
        ? button.textContent
        : "Find Similar Movies";

    if (button) {

        button.disabled = true;

        button.textContent = "Finding...";
    }


    // Loading animation

    results.innerHTML = `

        <div class="recommendation-loading">

            <div class="loading-spinner"></div>

            <h3>Finding Your Next Favourite</h3>

            <p>Searching movies and matching your taste...</p>

        </div>

        <div class="skeleton-grid">

            ${Array.from({ length: 6 }, () => `

                <div class="skeleton-card">

                    <div class="skeleton-poster"></div>

                    <div class="skeleton-info">

                        <div class="skeleton-line title"></div>

                        <div class="skeleton-line short"></div>

                        <div class="skeleton-line"></div>

                    </div>

                </div>

            `).join("")}

        </div>
    `;

    setLoading(results, true);

    try {

        const data = await fetchJSON(API.recommend, {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({
                movie: movieName
            })
        });

        if (!isLatestRequest("recommend", requestId)) return;

        results.innerHTML = "";

        if (!Array.isArray(data) || data.length === 0) {

            results.innerHTML =
                '<p class="empty-message">No recommendations found. Try another movie or genre.</p>';

            return;
        }


        // Display recommendations

        const fragment = document.createDocumentFragment();

        data.forEach(movie => {

            const card = createMovieCard(
                movie,
                "recommendation"
            );

            const genre = document.createElement("p");

            genre.textContent =
                "Genres: " + (movie.genres || "Unknown");

            const count = document.createElement("p");

            count.textContent =
                "Ratings: " + (movie.rating_count || 0);

            const content = card.querySelector(
                ".movie-card-content"
            );

            content.append(genre, count);

            fragment.appendChild(card);
        });

        results.appendChild(fragment);

    } catch (error) {

        if (!isLatestRequest("recommend", requestId)) return;

        console.error("Recommendation error:", error);

        results.innerHTML = "";

        const message = document.createElement("p");

        message.className = "error-message";

        message.textContent =
            error.message || "Unable to generate recommendations right now.";

        results.appendChild(message);

    } finally {

        if (isLatestRequest("recommend", requestId)) {

            if (button) {

                button.disabled = false;

                button.textContent = originalButtonText;
            }

            setLoading(results, false);
        }
    }
}


// ========================================
// MOVIE DETAILS
// ========================================

async function openMovieDetails(movieId) {

    const modal = getElement("movieModal");

    const details = getElement("movieDetails");

    if (!modal || !details) return;

    const requestId = startRequest("details");

    modal.classList.remove("hidden");

    details.innerHTML =
        '<p>Loading movie details...</p>';

    try {

        const movie = await fetchJSON(
            API.movie + encodeURIComponent(movieId)
        );

        if (!isLatestRequest("details", requestId)) return;


        // Cast and director

        const cast = movie.credits?.cast || [];

        const director = movie.credits?.crew?.find(
            person => person.job === "Director"
        );


        // Trailer

        const trailer = movie.videos?.results?.find(
            video =>
                video.site === "YouTube" &&
                video.type === "Trailer"
        );


        // Poster

        const poster = getPoster(movie.poster_path);


        // Display details

        details.innerHTML = `

            <div class="movie-detail-layout">

                <img
                    class="detail-poster"
                    src="${poster}"
                    alt="${escapeHTML(movie.title || "Movie")} poster"
                    onerror="this.onerror=null;this.src='${FALLBACK_POSTER}'">

                <div class="detail-info">

                    <h2>${escapeHTML(movie.title || "")}</h2>

                    <p>
                        ⭐ ${Number(movie.vote_average || 0).toFixed(1)} / 10
                    </p>

                    <p>
                        Release: ${escapeHTML(movie.release_date || "Unknown")}
                    </p>

                    <p>
                        Runtime: ${Number(movie.runtime) || "Unknown"} minutes
                    </p>

                    <p>
                        Language:
                        ${escapeHTML((movie.original_language || "").toUpperCase())}
                    </p>

                    <p>
                        Genres:
                        ${(movie.genres || [])
                            .map(g => escapeHTML(g.name))
                            .join(", ")}
                    </p>

                    <p>
                        Director:
                        ${escapeHTML(director?.name || "Unknown")}
                    </p>

                    <h3>Overview</h3>

                    <p>
                        ${escapeHTML(movie.overview || "No overview available.")}
                    </p>

                    <h3>Cast</h3>

                    <p>
                        ${cast.slice(0, 8)
                            .map(person => escapeHTML(person.name))
                            .join(", ") || "Cast information unavailable."}
                    </p>

                    ${trailer && trailer.key ? `

                        <a
                            class="trailer-button"
                            href="https://www.youtube.com/watch?v=${encodeURIComponent(trailer.key)}"
                            target="_blank"
                            rel="noopener noreferrer">

                            ▶ Watch Trailer

                        </a>

                    ` : ""}

                </div>

            </div>
        `;


        // Save recently viewed movie

        const recent = getStoredMovies(STORAGE.recent);

        const updated = [
            movie,
            ...recent.filter(
                item => getMovieKey(item) !== getMovieKey(movie)
            )
        ].slice(0, 20);

        saveStoredMovies(STORAGE.recent, updated);

        renderLibrary();

    } catch (error) {

        if (!isLatestRequest("details", requestId)) return;

        console.error("Movie details error:", error);

        details.innerHTML =
            '<p class="error-message">Unable to load movie details. Please try again.</p>';
    }
}


// ========================================
// ESCAPE HTML
// ========================================

function escapeHTML(value) {

    return String(value).replace(/[&<>"']/g, character => ({

        "&": "&amp;",
        "<": "&lt;",
        ">": "&gt;",
        '"': "&quot;",
        "'": "&#39;"

    })[character]);
}


// ========================================
// WATCHLIST / FAVOURITES / RECENT
// ========================================

function renderLibrary() {

    displayMovies(
        "watchlistMovies",
        getStoredMovies(STORAGE.watchlist)
    );

    displayMovies(
        "favoriteMovies",
        getStoredMovies(STORAGE.favorites)
    );

    displayMovies(
        "recentMovies",
        getStoredMovies(STORAGE.recent)
    );
}


// ========================================
// PAGE NAVIGATION
// ========================================

function closeMobileMenu() {

    const sidebar = document.querySelector(".sidebar");

    const menuButton = getElement("mobileMenuButton");

    if (sidebar) {
        sidebar.classList.remove("mobile-open");
    }

    if (menuButton) {
        menuButton.setAttribute("aria-expanded", "false");
    }
}


function showPage(pageId) {

    document.querySelectorAll(".page-section").forEach(section => {

        section.classList.add("hidden");
    });

    const page = getElement(pageId);

    if (page) {
        page.classList.remove("hidden");
    }

    // Update navigation

    document.querySelectorAll(".nav-link").forEach(link => {

        link.classList.toggle(
            "active",
            link.dataset.view === pageId
        );
    });

    closeMobileMenu();

    // Refresh saved movies

    if (
        pageId === "watchlist" ||
        pageId === "favorites" ||
        pageId === "recent"
    ) {
        renderLibrary();
    }
}


// ========================================
// SIDEBAR NAVIGATION
// ========================================

document.querySelectorAll(".nav-link").forEach(link => {

    link.addEventListener("click", event => {

        event.preventDefault();

        const view = link.dataset.view;

        if (
            view === "browse" ||
            view === "trending" ||
            view === "indian"
        ) {

            showPage("browse");

            const targetId = {

                browse: "browse",
                trending: "trending",
                indian: "indian-cinema"

            }[view];

            getElement(targetId)?.scrollIntoView({

                behavior: "smooth",

                block: "start"
            });

            document.querySelectorAll(".nav-link").forEach(item => {

                item.classList.toggle(
                    "active",
                    item === link
                );
            });

        } else {

            showPage(view);
        }
    });
});


// ========================================
// SEARCH BUTTON
// ========================================

getElement("searchButton")?.addEventListener(
    "click",
    searchMovies
);


getElement("searchInput")?.addEventListener(
    "keydown",
    event => {

        if (event.key === "Enter") {
            searchMovies();
        }
    }
);


// ========================================
// RECOMMENDATION INPUT
// ========================================

getElement("movieInput")?.addEventListener(
    "keydown",
    event => {

        if (event.key === "Enter") {
            getRecommendations();
        }
    }
);


// ========================================
// HERO BUTTONS
// ========================================

getElement("exploreButton")?.addEventListener(
    "click",
    () => {

        getElement("trending")?.scrollIntoView({
            behavior: "smooth"
        });
    }
);


getElement("trendingButton")?.addEventListener(
    "click",
    () => {

        getElement("trending")?.scrollIntoView({
            behavior: "smooth"
        });
    }
);


// ========================================
// VIEW ALL TRENDING
// ========================================

document.querySelectorAll(".view-all-button").forEach(button => {

    button.addEventListener("click", () => {

        showPage("browse");

        getElement("trending")?.scrollIntoView({

            behavior: "smooth",

            block: "start"
        });

        document.querySelectorAll(".nav-link").forEach(link => {

            link.classList.toggle(
                "active",
                link.dataset.view === "trending"
            );
        });
    });
});


// ========================================
// INDIAN LANGUAGE FILTERS
// ========================================

document.querySelectorAll(".language-button").forEach(button => {

    button.addEventListener("click", () => {

        document.querySelectorAll(".language-button").forEach(item => {

            item.classList.remove("active");
        });

        button.classList.add("active");

        loadIndianMovies(button.dataset.language || "all");
    });
});


// ========================================
// CLOSE MOVIE DETAILS
// ========================================

function closeMovieModal() {

    getElement("movieModal")?.classList.add("hidden");
}

getElement("closeModal")?.addEventListener(
    "click",
    closeMovieModal
);


getElement("movieModal")?.addEventListener(
    "click",
    event => {

        if (event.target.id === "movieModal") {
            closeMovieModal();
        }
    }
);


// ========================================
// KEYBOARD SHORTCUTS
// ========================================

document.addEventListener("keydown", event => {

    if (event.key === "Escape") {

        closeMovieModal();

        closeMobileMenu();
    }
});


// ========================================
// MOBILE SIDEBAR
// ========================================

getElement("mobileMenuButton")?.addEventListener(
    "click",
    () => {

        const sidebar = document.querySelector(".sidebar");

        const button = getElement("mobileMenuButton");

        if (!sidebar || !button) return;

        const isOpen = sidebar.classList.toggle("mobile-open");

        button.setAttribute("aria-expanded", String(isOpen));
    }
);


// Close sidebar when clicking outside it

document.addEventListener("click", event => {

    const sidebar = document.querySelector(".sidebar");

    const menuButton = getElement("mobileMenuButton");

    if (!sidebar || !menuButton) return;

    const isOpen = sidebar.classList.contains("mobile-open");

    if (
        isOpen &&
        !sidebar.contains(event.target) &&
        !menuButton.contains(event.target)
    ) {
        closeMobileMenu();
    }
});


// ========================================
// INITIALIZE STREAMFIX
// ========================================

function initializeStreamFix() {

    loadTrendingMovies();

    loadIndianMovies();

    renderLibrary();

    console.log("StreamFix is ready!");
}


if (document.readyState === "loading") {

    document.addEventListener(
        "DOMContentLoaded",
        initializeStreamFix
    );

} else {

    initializeStreamFix();
}
