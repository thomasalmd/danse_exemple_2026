"""Service de gestion des favoris via session_state."""

import streamlit as st

FAVORITES_KEY = "favorites"


def _ensure_initialized():
    """Initialise la liste des favoris dans session_state si nécessaire."""
    if FAVORITES_KEY not in st.session_state:
        st.session_state[FAVORITES_KEY] = []


def get_favorites() -> list[str]:
    """Retourne la liste des IDs de mouvements favoris."""
    _ensure_initialized()
    return st.session_state[FAVORITES_KEY]


def add_favorite(move_id: str):
    """Ajoute un mouvement aux favoris."""
    _ensure_initialized()
    if move_id not in st.session_state[FAVORITES_KEY]:
        st.session_state[FAVORITES_KEY].append(move_id)


def remove_favorite(move_id: str):
    """Retire un mouvement des favoris."""
    _ensure_initialized()
    if move_id in st.session_state[FAVORITES_KEY]:
        st.session_state[FAVORITES_KEY].remove(move_id)


def is_favorite(move_id: str) -> bool:
    """Vérifie si un mouvement est dans les favoris."""
    _ensure_initialized()
    return move_id in st.session_state[FAVORITES_KEY]


def toggle_favorite(move_id: str):
    """Bascule l'état favori d'un mouvement."""
    if is_favorite(move_id):
        remove_favorite(move_id)
    else:
        add_favorite(move_id)


def count_favorites() -> int:
    """Retourne le nombre de favoris."""
    return len(get_favorites())
