# Kart-Engine v2.3
from pathlib import Path

import pygame


FONT_DIRECTORY = Path(__file__).resolve().parents[1] / "assets" / "fonts"


def load_ui_font(filename: str, size: int) -> pygame.font.Font:
    """Charge une police du projet ou la police fournie avec Pygame en secours."""
    try:
        font = pygame.font.Font(str(FONT_DIRECTORY / filename), size)
        # Certaines erreurs de fichier n'apparaissent qu'au premier rendu.
        font.render("Ééàç", True, (255, 255, 255))
        return font
    except (OSError, pygame.error):
        return pygame.font.Font(None, size)
