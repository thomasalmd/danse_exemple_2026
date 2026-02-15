"""Service de chargement et de validation des données de danse."""

import json
from config import DANCE_MOVES_FILE


def load_dance_data(filepath: str = DANCE_MOVES_FILE) -> list[dict]:
    """Charge les données depuis le fichier JSON.

    Returns:
        Liste des styles avec leurs mouvements.

    Raises:
        FileNotFoundError: Si le fichier n'existe pas.
        json.JSONDecodeError: Si le JSON est mal formé.
    """
    with open(filepath, "r", encoding="utf-8") as f:
        data = json.load(f)

    if not isinstance(data, list):
        raise ValueError("Le fichier JSON doit contenir une liste de styles.")

    return data


def get_style_names(data: list[dict]) -> list[str]:
    """Retourne la liste des noms de styles disponibles."""
    return [style["style_name"] for style in data]


def get_style_by_id(data: list[dict], style_id: str) -> dict | None:
    """Retourne un style par son identifiant."""
    for style in data:
        if style["style_id"] == style_id:
            return style
    return None
