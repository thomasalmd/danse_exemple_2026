"""Service de génération de séances d'entraînement personnalisées."""

import random
from config import SESSION_STRUCTURE


def generate_workout(
    moves: list[dict],
    style: str | None,
    duration: int,
    level: str,
    objective: str,
) -> dict | None:
    """Génère une séance structurée à partir des paramètres.

    Args:
        moves: Liste complète des mouvements (format aplati).
        style: Nom du style (None pour tous les styles).
        duration: Durée en minutes.
        level: Niveau cible.
        objective: Objectif (Technique / Cardio / Mix).

    Returns:
        Dictionnaire structuré de la séance ou None si pas assez de mouvements.
    """
    # Filtrer les mouvements disponibles
    available = _filter_for_workout(moves, style, level, objective)

    if len(available) < 3:
        return None

    # Calculer le nombre de mouvements par phase
    total_slots = max(3, duration // 5)
    phases = {}

    for phase_name, ratio in SESSION_STRUCTURE.items():
        count = max(1, round(total_slots * ratio))
        phases[phase_name] = count

    # Sélectionner les mouvements pour chaque phase
    workout = {}
    used_ids = set()

    # Échauffement : mouvements faciles
    warmup_pool = sorted(available, key=lambda m: m["difficulty_score"])
    workout["Échauffement"] = _pick_moves(
        warmup_pool, phases["Échauffement"], used_ids
    )

    # Retour au calme : mouvements faciles aussi
    cooldown_pool = sorted(available, key=lambda m: m["difficulty_score"])
    workout["Retour au calme"] = _pick_moves(
        cooldown_pool, phases["Retour au calme"], used_ids
    )

    # Partie principale : mouvements adaptés à l'objectif
    main_pool = _sort_by_objective(available, objective)
    workout["Partie principale"] = _pick_moves(
        main_pool, phases["Partie principale"], used_ids
    )

    # Si pas assez de mouvements uniques, autoriser les répétitions
    for phase_name in workout:
        if len(workout[phase_name]) < phases[phase_name]:
            remaining = phases[phase_name] - len(workout[phase_name])
            extra = random.sample(available, min(remaining, len(available)))
            workout[phase_name].extend(extra)

    # Calculer les durées par mouvement
    time_per_phase = {}
    for phase_name, ratio in SESSION_STRUCTURE.items():
        phase_duration = round(duration * ratio)
        move_count = len(workout[phase_name])
        time_per_move = phase_duration // max(1, move_count)
        time_per_phase[phase_name] = time_per_move

    return {
        "duration": duration,
        "level": level,
        "style": style or "Tous les styles",
        "objective": objective,
        "phases": workout,
        "time_per_phase": time_per_phase,
    }


def _filter_for_workout(
    moves: list[dict], style: str | None, level: str, objective: str
) -> list[dict]:
    """Filtre les mouvements pour la génération de séance."""
    result = moves

    if style:
        result = [m for m in result if m.get("style_name") == style]

    # Adapter la difficulté selon le niveau
    level_max = {"Débutant": 2, "Intermédiaire": 3, "Avancé": 5}
    max_diff = level_max.get(level, 5)
    result = [m for m in result if m.get("difficulty_score", 0) <= max_diff]

    return result


def _sort_by_objective(moves: list[dict], objective: str) -> list[dict]:
    """Trie les mouvements selon l'objectif de la séance."""
    if objective == "Technique":
        return sorted(moves, key=lambda m: m.get("difficulty_score", 0), reverse=True)
    elif objective == "Cardio":
        cardio_tags = {"cardio", "energie", "percutant", "dynamique"}
        return sorted(
            moves,
            key=lambda m: len(set(m.get("tags", [])) & cardio_tags),
            reverse=True,
        )
    else:  # Mix
        shuffled = moves.copy()
        random.shuffle(shuffled)
        return shuffled


def _pick_moves(
    pool: list[dict], count: int, used_ids: set[str]
) -> list[dict]:
    """Sélectionne des mouvements uniques depuis un pool."""
    picked = []
    for move in pool:
        if move["id"] not in used_ids:
            picked.append(move)
            used_ids.add(move["id"])
            if len(picked) >= count:
                break
    return picked
