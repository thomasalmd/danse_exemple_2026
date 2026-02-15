"""Composant sidebar avec tous les filtres."""

import streamlit as st
from config import LEVELS, MAX_DIFFICULTY


def render_sidebar(style_names: list[str], all_tags: list[str]) -> dict:
    """Affiche la sidebar de filtres et retourne les valeurs sélectionnées.

    Returns:
        Dictionnaire contenant tous les filtres actifs.
    """
    st.sidebar.header("🔍 Filtres")

    # Recherche texte
    search_text = st.sidebar.text_input(
        "Rechercher un mouvement",
        placeholder="Nom ou mot-clé...",
    )

    st.sidebar.divider()

    # Filtre par style
    selected_styles = st.sidebar.multiselect(
        "Styles de danse",
        options=style_names,
        default=[],
        placeholder="Tous les styles",
    )

    # Filtre par niveau
    selected_levels = st.sidebar.multiselect(
        "Niveau",
        options=LEVELS,
        default=[],
        placeholder="Tous les niveaux",
    )

    # Filtre par difficulté
    difficulty_range = st.sidebar.slider(
        "Difficulté",
        min_value=1,
        max_value=MAX_DIFFICULTY,
        value=(1, MAX_DIFFICULTY),
    )

    # Filtre par tags
    selected_tags = st.sidebar.multiselect(
        "Tags",
        options=all_tags,
        default=[],
        placeholder="Tous les tags",
    )

    return {
        "search_text": search_text,
        "styles": selected_styles if selected_styles else None,
        "levels": selected_levels if selected_levels else None,
        "difficulty_range": difficulty_range,
        "tags": selected_tags if selected_tags else None,
    }
