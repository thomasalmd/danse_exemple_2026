"""Configuration centrale de l'application DanceMove Library Pro."""

import os

# Chemins
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
DANCE_MOVES_FILE = os.path.join(DATA_DIR, "dance_moves.json")

# Paramètres de l'application
APP_TITLE = "DanceMove Library Pro"
APP_ICON = "🎵"

# Niveaux disponibles
LEVELS = ["Débutant", "Intermédiaire", "Avancé"]

# Couleurs des badges de niveau
LEVEL_COLORS = {
    "Débutant": "#2ecc71",
    "Intermédiaire": "#f39c12",
    "Avancé": "#e74c3c",
}

# Durées de séance disponibles (en minutes)
SESSION_DURATIONS = [15, 30, 45]

# Objectifs de séance
SESSION_OBJECTIVES = ["Technique", "Cardio", "Mix"]

# Structure de séance (proportions par phase)
SESSION_STRUCTURE = {
    "Échauffement": 0.2,
    "Partie principale": 0.6,
    "Retour au calme": 0.2,
}

# Difficulté max
MAX_DIFFICULTY = 5
