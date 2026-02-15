"""Composant d'affichage des statistiques et graphiques."""

import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from collections import Counter
from config import LEVEL_COLORS
from services.favorites_manager import count_favorites


def render_statistics(all_moves: list[dict], styles_data: list[dict]):
    """Affiche la page complète de statistiques.

    Args:
        all_moves: Liste aplatie de tous les mouvements.
        styles_data: Données brutes des styles.
    """
    st.header("📊 Statistiques")

    if not all_moves:
        st.info("Aucune donnée disponible pour les statistiques.")
        return

    # Métriques clés
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Total mouvements", len(all_moves))
    with col2:
        st.metric("Styles disponibles", len(styles_data))
    with col3:
        tags_count = len(set(t for m in all_moves for t in m.get("tags", [])))
        st.metric("Tags uniques", tags_count)
    with col4:
        st.metric("Favoris", count_favorites())

    st.divider()

    col_left, col_right = st.columns(2)

    with col_left:
        _chart_moves_per_style(styles_data)

    with col_right:
        _chart_level_distribution(all_moves)

    st.divider()

    col_left2, col_right2 = st.columns(2)

    with col_left2:
        _chart_difficulty_distribution(all_moves)

    with col_right2:
        _chart_top_tags(all_moves)


def _chart_moves_per_style(styles_data: list[dict]):
    """Graphique : nombre de mouvements par style."""
    st.subheader("Mouvements par style")
    data = {
        s["style_name"]: len(s.get("moves", [])) for s in styles_data
    }
    fig = px.bar(
        x=list(data.keys()),
        y=list(data.values()),
        labels={"x": "Style", "y": "Nombre de mouvements"},
        color=list(data.keys()),
        color_discrete_sequence=px.colors.qualitative.Set2,
    )
    fig.update_layout(showlegend=False, height=350)
    st.plotly_chart(fig, use_container_width=True)


def _chart_level_distribution(all_moves: list[dict]):
    """Graphique : répartition par niveau."""
    st.subheader("Répartition par niveau")
    level_counts = Counter(m.get("level", "Inconnu") for m in all_moves)

    labels = list(level_counts.keys())
    values = list(level_counts.values())
    colors = [LEVEL_COLORS.get(l, "#95a5a6") for l in labels]

    fig = go.Figure(
        data=[
            go.Pie(
                labels=labels,
                values=values,
                marker=dict(colors=colors),
                hole=0.4,
            )
        ]
    )
    fig.update_layout(height=350)
    st.plotly_chart(fig, use_container_width=True)


def _chart_difficulty_distribution(all_moves: list[dict]):
    """Graphique : distribution des scores de difficulté."""
    st.subheader("Distribution de la difficulté")
    difficulties = [m.get("difficulty_score", 1) for m in all_moves]
    fig = px.histogram(
        x=difficulties,
        nbins=5,
        labels={"x": "Score de difficulté", "y": "Nombre"},
        color_discrete_sequence=["#e74c3c"],
    )
    fig.update_layout(
        bargap=0.1,
        height=350,
        xaxis=dict(dtick=1),
    )
    st.plotly_chart(fig, use_container_width=True)


def _chart_top_tags(all_moves: list[dict]):
    """Graphique : tags les plus fréquents."""
    st.subheader("Tags les plus fréquents")
    all_tags = [t for m in all_moves for t in m.get("tags", [])]
    tag_counts = Counter(all_tags).most_common(10)

    if tag_counts:
        labels, values = zip(*tag_counts)
        fig = px.bar(
            x=list(values),
            y=list(labels),
            orientation="h",
            labels={"x": "Occurrences", "y": "Tag"},
            color_discrete_sequence=["#3498db"],
        )
        fig.update_layout(height=350, yaxis=dict(autorange="reversed"))
        st.plotly_chart(fig, use_container_width=True)
