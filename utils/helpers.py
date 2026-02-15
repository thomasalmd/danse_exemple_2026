"""Fonctions utilitaires partagées."""


def difficulty_stars(score: int, max_score: int = 5) -> str:
    """Retourne une représentation visuelle de la difficulté en étoiles."""
    filled = "★" * score
    empty = "☆" * (max_score - score)
    return filled + empty


def format_duration(minutes: int) -> str:
    """Formate une durée en minutes en texte lisible."""
    if minutes < 60:
        return f"{minutes} min"
    hours = minutes // 60
    remaining = minutes % 60
    if remaining == 0:
        return f"{hours}h"
    return f"{hours}h{remaining:02d}"


def extract_youtube_id(url: str) -> str | None:
    """Extrait l'identifiant YouTube d'une URL. Retourne None si invalide."""
    if not url or not isinstance(url, str):
        return None
    url = url.strip()
    # Format: https://www.youtube.com/watch?v=VIDEO_ID
    if "watch?v=" in url:
        video_id = url.split("watch?v=")[1].split("&")[0]
        return video_id if len(video_id) >= 5 else None
    # Format: https://youtu.be/VIDEO_ID
    if "youtu.be/" in url:
        video_id = url.split("youtu.be/")[1].split("?")[0]
        return video_id if len(video_id) >= 5 else None
    return None


def flatten_moves(styles: list[dict]) -> list[dict]:
    """Aplatit la structure styles > moves en liste de mouvements enrichis."""
    moves = []
    for style in styles:
        for move in style.get("moves", []):
            enriched = {
                **move,
                "style_id": style["style_id"],
                "style_name": style["style_name"],
            }
            moves.append(enriched)
    return moves


def get_all_tags(moves: list[dict]) -> list[str]:
    """Retourne la liste triée de tous les tags uniques."""
    tags = set()
    for move in moves:
        for tag in move.get("tags", []):
            tags.add(tag)
    return sorted(tags)
