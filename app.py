"""DanceMove Library Pro - Application principale Streamlit."""

import json
import streamlit as st

from config import APP_TITLE, APP_ICON, LEVELS, SESSION_DURATIONS, SESSION_OBJECTIVES
from services.data_loader import load_dance_data, get_style_names
from services.filters import filter_moves
from services.favorites_manager import (
    get_favorites,
    is_favorite,
    count_favorites,
)
from services.workout_generator import generate_workout
from utils.helpers import flatten_moves, get_all_tags, difficulty_stars, format_duration
from components.move_card import render_move_card
from components.sidebar import render_sidebar
from components.statistics import render_statistics

# --- Configuration de la page ---
st.set_page_config(
    page_title=APP_TITLE,
    page_icon=APP_ICON,
    layout="wide",
    initial_sidebar_state="expanded",
)


# --- Chargement des données ---
@st.cache_data
def load_data():
    """Charge les données avec gestion d'erreurs."""
    return load_dance_data()


def init_data():
    """Initialise les données et gère les erreurs."""
    try:
        data = load_data()
        return data, None
    except FileNotFoundError:
        return None, "Le fichier de données `dance_moves.json` est introuvable. Vérifiez qu'il existe dans le dossier `data/`."
    except json.JSONDecodeError:
        return None, "Le fichier `dance_moves.json` contient du JSON mal formé. Veuillez vérifier sa syntaxe."
    except ValueError as e:
        return None, f"Erreur de structure des données : {e}"


# --- Navigation ---
def main():
    """Point d'entrée principal de l'application."""
    data, error = init_data()

    if error:
        st.error(f"⚠️ {error}")
        st.stop()

    all_moves = flatten_moves(data)
    style_names = get_style_names(data)
    all_tags = get_all_tags(all_moves)

    # Navigation dans la sidebar
    st.sidebar.title(f"{APP_ICON} {APP_TITLE}")
    st.sidebar.divider()

    page = st.sidebar.radio(
        "Navigation",
        ["🏠 Accueil", "🔎 Explorer", "🏋️ Séance", "📊 Statistiques", "❤️ Favoris"],
        label_visibility="collapsed",
    )

    st.sidebar.divider()

    if page == "🏠 Accueil":
        page_home(data, all_moves)
    elif page == "🔎 Explorer":
        page_explore(all_moves, style_names, all_tags)
    elif page == "🏋️ Séance":
        page_workout(all_moves, style_names)
    elif page == "📊 Statistiques":
        page_statistics(all_moves, data)
    elif page == "❤️ Favoris":
        page_favorites(all_moves)


# --- Pages ---


def page_home(data: list[dict], all_moves: list[dict]):
    """Page d'accueil avec présentation des styles."""
    st.title(f"{APP_ICON} {APP_TITLE}")
    st.markdown(
        "Votre bibliothèque interactive de pas de danse. "
        "Explorez, apprenez et composez vos séances personnalisées."
    )

    st.divider()

    # Métriques
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Styles de danse", len(data))
    with col2:
        st.metric("Mouvements disponibles", len(all_moves))
    with col3:
        st.metric("Vos favoris", count_favorites())

    st.divider()
    st.subheader("Styles disponibles")

    # Afficher les styles en grille
    cols = st.columns(min(3, len(data)))
    for i, style in enumerate(data):
        with cols[i % len(cols)]:
            with st.container(border=True):
                st.markdown(f"### {style['style_name']}")
                st.caption(f"🌍 {style.get('origin', 'Origine inconnue')}")
                st.markdown(style.get("description", ""))
                moves_count = len(style.get("moves", []))
                st.markdown(f"**{moves_count}** mouvement{'s' if moves_count > 1 else ''}")


def page_explore(all_moves: list[dict], style_names: list[str], all_tags: list[str]):
    """Page d'exploration des mouvements avec filtres."""
    st.title("🔎 Explorer les mouvements")

    # Filtres dans la sidebar
    filters = render_sidebar(style_names, all_tags)

    # Appliquer les filtres
    filtered = filter_moves(
        all_moves,
        styles=filters["styles"],
        levels=filters["levels"],
        difficulty_range=filters["difficulty_range"],
        tags=filters["tags"],
        search_text=filters["search_text"],
    )

    # Résultats
    st.markdown(f"**{len(filtered)}** mouvement{'s' if len(filtered) != 1 else ''} trouvé{'s' if len(filtered) != 1 else ''}")

    if not filtered:
        st.info("Aucun mouvement ne correspond aux filtres sélectionnés. Essayez d'élargir vos critères.")
        return

    st.divider()

    # Affichage en grille de 2 colonnes
    for i in range(0, len(filtered), 2):
        cols = st.columns(2)
        for j, col in enumerate(cols):
            idx = i + j
            if idx < len(filtered):
                with col:
                    render_move_card(filtered[idx], show_style=True)


def page_workout(all_moves: list[dict], style_names: list[str]):
    """Page du générateur de séance intelligent."""
    st.title("🏋️ Générateur de séance")
    st.markdown("Créez une séance personnalisée adaptée à votre niveau et vos objectifs.")

    st.divider()

    # Paramètres de la séance
    col1, col2 = st.columns(2)

    with col1:
        selected_style = st.selectbox(
            "Style de danse",
            options=["Tous les styles"] + style_names,
        )
        duration = st.select_slider(
            "Durée de la séance",
            options=SESSION_DURATIONS,
            value=30,
            format_func=lambda x: format_duration(x),
        )

    with col2:
        level = st.selectbox("Votre niveau", options=LEVELS)
        objective = st.selectbox("Objectif", options=SESSION_OBJECTIVES)

    st.divider()

    if st.button("🎲 Générer ma séance", type="primary", use_container_width=True):
        style_filter = None if selected_style == "Tous les styles" else selected_style

        workout = generate_workout(all_moves, style_filter, duration, level, objective)

        if workout is None:
            st.warning(
                "Pas assez de mouvements disponibles pour ces critères. "
                "Essayez un autre style ou niveau."
            )
            return

        st.session_state["last_workout"] = workout

    # Afficher la dernière séance générée
    if "last_workout" in st.session_state:
        _display_workout(st.session_state["last_workout"])


def _display_workout(workout: dict):
    """Affiche une séance générée de manière structurée."""
    st.subheader(f"Séance {workout['objective']} — {format_duration(workout['duration'])}")
    st.caption(f"Style : {workout['style']} | Niveau : {workout['level']}")

    phase_icons = {
        "Échauffement": "🔥",
        "Partie principale": "💪",
        "Retour au calme": "🧘",
    }

    for phase_name, moves in workout["phases"].items():
        icon = phase_icons.get(phase_name, "▶️")
        time_per_move = workout["time_per_phase"].get(phase_name, 5)

        st.markdown(f"### {icon} {phase_name}")

        if not moves:
            st.caption("Aucun mouvement pour cette phase.")
            continue

        for i, move in enumerate(moves, 1):
            with st.container(border=True):
                col_num, col_info, col_time = st.columns([0.5, 4, 1])
                with col_num:
                    st.markdown(f"**{i}.**")
                with col_info:
                    stars = difficulty_stars(move.get("difficulty_score", 1))
                    st.markdown(f"**{move['name']}** {stars}")
                    st.caption(move.get("description", "")[:100] + "...")
                with col_time:
                    st.markdown(f"⏱️ {time_per_move} min")


def page_statistics(all_moves: list[dict], data: list[dict]):
    """Page des statistiques."""
    render_statistics(all_moves, data)


def page_favorites(all_moves: list[dict]):
    """Page des favoris."""
    st.title("❤️ Mes Favoris")

    favorites_ids = get_favorites()

    if not favorites_ids:
        st.info("Vous n'avez pas encore de favoris. Explorez les mouvements et ajoutez-en avec le bouton 🤍.")
        return

    # Filtrer les mouvements favoris
    favorite_moves = [m for m in all_moves if m["id"] in favorites_ids]

    if not favorite_moves:
        st.warning("Les mouvements favoris n'ont pas été trouvés dans la base de données.")
        return

    st.markdown(f"**{len(favorite_moves)}** mouvement{'s' if len(favorite_moves) != 1 else ''} en favoris")
    st.divider()

    for i in range(0, len(favorite_moves), 2):
        cols = st.columns(2)
        for j, col in enumerate(cols):
            idx = i + j
            if idx < len(favorite_moves):
                with col:
                    render_move_card(favorite_moves[idx], show_style=True)


if __name__ == "__main__":
    main()
