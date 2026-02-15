"""Composant carte de mouvement réutilisable."""

import streamlit as st
from config import LEVEL_COLORS
from utils.helpers import difficulty_stars, extract_youtube_id
from services.favorites_manager import is_favorite, toggle_favorite


def render_move_card(move: dict, show_style: bool = True):
    """Affiche une carte complète pour un mouvement de danse.

    Args:
        move: Dictionnaire du mouvement (format aplati avec style_name).
        show_style: Afficher le badge du style ou non.
    """
    move_id = move["id"]
    level = move.get("level", "Débutant")
    level_color = LEVEL_COLORS.get(level, "#95a5a6")
    stars = difficulty_stars(move.get("difficulty_score", 1))

    with st.container(border=True):
        # En-tête : nom + badges
        col_title, col_fav = st.columns([5, 1])

        with col_title:
            title_parts = [f"### {move['name']}"]
            st.markdown(" ".join(title_parts))

        with col_fav:
            fav_label = "❤️" if is_favorite(move_id) else "🤍"
            if st.button(fav_label, key=f"fav_{move_id}", help="Favoris"):
                toggle_favorite(move_id)
                st.rerun()

        # Badges
        badges = []
        if show_style and move.get("style_name"):
            badges.append(
                f'<span style="background:#3498db;color:white;padding:2px 10px;'
                f'border-radius:12px;font-size:0.8em;">{move["style_name"]}</span>'
            )
        badges.append(
            f'<span style="background:{level_color};color:white;padding:2px 10px;'
            f'border-radius:12px;font-size:0.8em;">{level}</span>'
        )
        badges.append(f'<span style="font-size:1em;">{stars}</span>')

        st.markdown(" ".join(badges), unsafe_allow_html=True)

        # Description
        st.markdown(f"_{move.get('description', '')}_")

        # Tags
        tags = move.get("tags", [])
        if tags:
            tag_html = " ".join(
                f'<span style="background:#ecf0f1;color:#2c3e50;padding:2px 8px;'
                f'border-radius:8px;font-size:0.75em;margin-right:4px;">'
                f"#{tag}</span>"
                for tag in tags
            )
            st.markdown(tag_html, unsafe_allow_html=True)

        # Muscles ciblés
        muscles = move.get("muscle_focus", [])
        if muscles:
            st.markdown(f"**Muscles :** {', '.join(muscles)}")

        # Vidéo
        video_url = move.get("video_url", "")
        video_id = extract_youtube_id(video_url)
        if video_id:
            with st.expander("▶️ Voir la vidéo"):
                st.video(video_url)
        elif video_url:
            st.caption("⚠️ URL vidéo invalide ou indisponible.")
