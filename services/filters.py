"""Service de filtrage des mouvements de danse."""


def filter_moves(
    moves: list[dict],
    styles: list[str] | None = None,
    levels: list[str] | None = None,
    difficulty_range: tuple[int, int] | None = None,
    tags: list[str] | None = None,
    search_text: str = "",
) -> list[dict]:
    """Filtre les mouvements selon les critères donnés.

    Args:
        moves: Liste complète des mouvements (format aplati).
        styles: Noms de styles à inclure (None = tous).
        levels: Niveaux à inclure (None = tous).
        difficulty_range: Tuple (min, max) de difficulté.
        tags: Tags requis (au moins un doit correspondre).
        search_text: Texte libre à chercher dans le nom et la description.

    Returns:
        Liste filtrée de mouvements.
    """
    results = moves

    if styles:
        results = [m for m in results if m.get("style_name") in styles]

    if levels:
        results = [m for m in results if m.get("level") in levels]

    if difficulty_range:
        min_d, max_d = difficulty_range
        results = [
            m for m in results if min_d <= m.get("difficulty_score", 0) <= max_d
        ]

    if tags:
        results = [
            m for m in results if any(t in m.get("tags", []) for t in tags)
        ]

    if search_text:
        search_lower = search_text.lower()
        results = [
            m
            for m in results
            if search_lower in m.get("name", "").lower()
            or search_lower in m.get("description", "").lower()
        ]

    return results
