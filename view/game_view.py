import pygame
from constants import (
    WINDOW_WIDTH, WINDOW_HEIGHT,
    COLOR_BG, COLOR_TEXT, COLOR_ACCENT, COLOR_PANEL, COLOR_PANEL_BORDER,
    COLOR_WHITE, COLOR_MUTED, PLAYER_PANEL_COLORS,
    UI_FONT_SIZE, UI_SMALL_FONT_SIZE, UI_LABEL_FONT_SIZE,
    UI_HEADING_FONT_SIZE, UI_TITLE_FONT_SIZE,
    MENU_PLAYER_CARD_WIDTH, MENU_PLAYER_CARD_HEIGHT, MENU_PLAYER_CARD_GAP,
    MENU_KEY_SIZE, MENU_KEY_ROW_HEIGHT, HUD_PANEL_WIDTH, HUD_PANEL_HEIGHT,
    GameState
)
from model.game_model import GameModel
from view.circuit_view import CircuitView
from view.ui_fonts import load_ui_font


class GameView:
    """Gère l'affichage principal du jeu (menus et écran de course)."""

    def __init__(self, screen: pygame.Surface):
        """Initialise la vue principale avec la fenêtre Pygame."""
        self.screen = screen
        self.font = load_ui_font("AtkinsonHyperlegible-Bold.ttf", UI_FONT_SIZE)
        self.small_font = load_ui_font("AtkinsonHyperlegible-Bold.ttf", UI_SMALL_FONT_SIZE)
        self.label_font = load_ui_font("AtkinsonHyperlegible-Bold.ttf", UI_LABEL_FONT_SIZE)
        self.heading_font = load_ui_font("AtkinsonHyperlegible-Bold.ttf", UI_HEADING_FONT_SIZE)
        self.title_font = load_ui_font("Audiowide-Regular.ttf", UI_TITLE_FONT_SIZE)
        self.muted_color = COLOR_MUTED
        self.circuit_view = CircuitView()

    def _text(self, text, font, color, center) -> None:
        """Dessine un texte centre sur la position indiquee."""
        surface = font.render(text, True, color)
        self.screen.blit(surface, surface.get_rect(center=center))

    def _panel(self, rect: pygame.Rect, border=COLOR_PANEL_BORDER, fill=COLOR_PANEL) -> None:
        """Dessine un panneau arrondi avec une bordure."""
        pygame.draw.rect(self.screen, fill, rect, border_radius=12)
        pygame.draw.rect(self.screen, border, rect, 1, border_radius=12)

    def draw(self, model: GameModel) -> None:
        """Dessine l'écran correspondant à l'état courant du modèle."""
        self.screen.fill(COLOR_BG)
        if model.state == GameState.MENU:
            self._draw_menu(model)
        elif model.state == GameState.RACING:
            self._draw_racing(model)
        elif model.state == GameState.FINISHED:
            self._draw_racing(model)
            self._draw_result(model)
        pygame.display.flip()

    def _draw_menu(self, model: GameModel) -> None:
        """Affiche la selection du circuit et les commandes des deux joueurs."""
        cx = WINDOW_WIDTH // 2
        self._text("COURSE 2D", self.title_font, COLOR_TEXT, (cx, 82))
        pygame.draw.rect(self.screen, COLOR_ACCENT, (cx - 30, 121, 60, 4), border_radius=2)
        self._text("DEUX JOUEURS  /  UN CLAVIER", self.small_font,
                   self.muted_color, (cx, 150))

        circuit_rect = pygame.Rect(cx - 270, 182, 540, 90)
        self._panel(circuit_rect, COLOR_ACCENT)
        number = model.selected_circuit_index + 1
        self._text(f"CIRCUIT  {number:02d} / {len(model.circuit_names):02d}",
                   self.small_font, self.muted_color, (cx, 205))
        self._text(model.get_selected_circuit_name(), self.heading_font,
                   COLOR_TEXT, (cx, 242))

        arrow_y = circuit_rect.centery
        pygame.draw.polygon(self.screen, COLOR_ACCENT, [
            (circuit_rect.left - 38, arrow_y),
            (circuit_rect.left - 22, arrow_y - 11),
            (circuit_rect.left - 22, arrow_y + 11),
        ])
        pygame.draw.polygon(self.screen, COLOR_ACCENT, [
            (circuit_rect.right + 38, arrow_y),
            (circuit_rect.right + 22, arrow_y - 11),
            (circuit_rect.right + 22, arrow_y + 11),
        ])
        self._text("Appuyer sur les flèches pour choisir un circuit", self.small_font,
                   self.muted_color, (cx, 297))

        play_rect = pygame.Rect(cx - 180, 324, 360, 50)
        pygame.draw.rect(self.screen, COLOR_ACCENT, play_rect, border_radius=10)
        self._text("ENTRÉE   Lancer la course", self.font, COLOR_BG, play_rect.center)

        controls = [
            ("JOUEUR 1", "Z Q S D  /  W A S D", ("Z", "S", "Q", "D")),
            ("JOUEUR 2", "Flèches du clavier", ("up", "down", "left", "right")),
        ]
        actions = ("Accélérer", "Freiner / Reculer", "Tourner à gauche", "Tourner à droite")
        left = cx - MENU_PLAYER_CARD_WIDTH - MENU_PLAYER_CARD_GAP // 2
        for index, (label, subtitle, keys) in enumerate(controls):
            rect = pygame.Rect(left + index * (MENU_PLAYER_CARD_WIDTH + MENU_PLAYER_CARD_GAP),
                               410, MENU_PLAYER_CARD_WIDTH, MENU_PLAYER_CARD_HEIGHT)
            color = PLAYER_PANEL_COLORS[index]
            self._panel(rect, color, color)
            self._text(label, self.heading_font, COLOR_WHITE, (rect.centerx, rect.y + 23))
            self._text(subtitle, self.small_font, COLOR_WHITE, (rect.centerx, rect.y + 52))
            for row, (key, action) in enumerate(zip(keys, actions)):
                key_rect = pygame.Rect(rect.x + 28, rect.bottom + 20 + row * MENU_KEY_ROW_HEIGHT,
                                       MENU_KEY_SIZE, MENU_KEY_SIZE)
                self._draw_key(key_rect, key)
                surface = self.font.render(action, True, COLOR_WHITE)
                self.screen.blit(surface, surface.get_rect(midleft=(key_rect.right + 16, key_rect.centery)))
        self._text("ÉCHAP   Quitter le jeu", self.small_font,
                   self.muted_color, (cx, 723))

    def _draw_key(self, rect: pygame.Rect, key: str) -> None:
        """Dessine une touche ; les fleches ne dependent pas de la police."""
        pygame.draw.rect(self.screen, COLOR_PANEL, rect, border_radius=6)
        pygame.draw.rect(self.screen, COLOR_WHITE, rect, 1, border_radius=6)
        directions = {"up": (0, -1), "down": (0, 1), "left": (-1, 0), "right": (1, 0)}
        if key not in directions:
            self._text(key, self.font, COLOR_WHITE, rect.center)
            return
        dx, dy = directions[key]
        cx, cy = rect.center
        tip = (cx + dx * 8, cy + dy * 8)
        pygame.draw.line(self.screen, COLOR_WHITE, (cx - dx * 8, cy - dy * 8), tip, 2)
        pygame.draw.lines(self.screen, COLOR_WHITE, False, [
            (tip[0] - dx * 6 - dy * 5, tip[1] - dy * 6 + dx * 5), tip,
            (tip[0] - dx * 6 + dy * 5, tip[1] - dy * 6 - dx * 5),
        ], 2)

    def _draw_racing(self, model: GameModel) -> None:
        """Affiche le circuit, les traces de derapage et les voitures."""
        if model.circuit is None:
            return

        self.circuit_view.draw(self.screen, model.circuit)
        for car in model.cars:
            for mx, my, _ in car.drift_marks:
                pygame.draw.circle(self.screen, (35, 35, 40), (int(mx), int(my)), 3)

        for car in model.cars:
            surf, rect = car.get_rotated_sprite()
            self.screen.blit(surf, rect)

        # Les informations restent dans les bordures vides, hors de la piste.
        self._text(model.circuit.name, self.small_font, COLOR_TEXT, (128, 21))
        self._text("ÉCHAP  Retour au menu", self.small_font, self.muted_color, (128, 44))
        if model.race is not None:
            for player_id, car in enumerate(model.cars, start=1):
                panel = pygame.Rect(256 + (player_id - 1) * (HUD_PANEL_WIDTH + 16),
                                    4, HUD_PANEL_WIDTH, HUD_PANEL_HEIGHT)
                color = PLAYER_PANEL_COLORS[player_id - 1]
                self._panel(panel, color, color)
                self._text(f"J{player_id}", self.heading_font, COLOR_WHITE, (panel.x + 40, 32))
                visited = model.race.get_visited_count(player_id)
                total = model.race.checkpoint_count
                laps = model.race.get_completed_laps(player_id)
                self._text("CHECKPOINTS", self.label_font, COLOR_WHITE, (panel.x + 155, 16))
                self._text(f"{visited} / {total}", self.font, COLOR_WHITE, (panel.x + 155, 43))
                self._text("TOURS TERMINÉS", self.label_font, COLOR_WHITE, (panel.x + 290, 16))
                self._text(f"{laps} / {model.race.total_laps}", self.font,
                           COLOR_WHITE, (panel.x + 290, 43))

    def _draw_result(self, model: GameModel) -> None:
        """Affiche le resultat au-dessus du circuit fige."""
        if model.race is None:
            return

        shade = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.SRCALPHA)
        shade.fill((0, 0, 0, 195))
        self.screen.blit(shade, (0, 0))
        panel = pygame.Rect(0, 0, 640, 430)
        panel.center = (WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2)
        if model.race.is_draw:
            accent = COLOR_ACCENT
            title = "ÉGALITÉ !"
            result = "Vous avez terminé ensemble."
        else:
            accent = model.cars[model.race.winner - 1].color
            title = "VICTOIRE !"
            result = f"Le joueur {model.race.winner} remporte la course."
        self._panel(panel, accent)
        cx = panel.centerx
        self._text("COURSE TERMINÉE", self.small_font, self.muted_color, (cx, panel.y + 35))
        self._text(title, self.title_font, accent, (cx, panel.y + 92))
        self._text(result, self.font, COLOR_TEXT, (cx, panel.y + 145))
        self._text(model.circuit.name, self.small_font, self.muted_color, (cx, panel.y + 183))

        for player_id, car in enumerate(model.cars, start=1):
            row = pygame.Rect(panel.x + 40, panel.y + 215 + (player_id - 1) * 52, 560, 42)
            pygame.draw.rect(self.screen, COLOR_BG, row, border_radius=6)
            self._text(f"JOUEUR {player_id}", self.small_font, car.color, (row.x + 85, row.centery))
            laps = model.race.get_completed_laps(player_id)
            self._text(f"{laps} / {model.race.total_laps} tours terminés", self.font,
                       COLOR_TEXT, (row.x + 365, row.centery))

        action = pygame.Rect(panel.x + 40, panel.y + 344, 560, 50)
        pygame.draw.rect(self.screen, COLOR_ACCENT, action, border_radius=8)
        self._text("ENTRÉE / ÉCHAP   Retour au menu", self.font, COLOR_BG, action.center)
