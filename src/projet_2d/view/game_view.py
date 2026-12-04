# Kart-Engine v2.3
from math import sin

import pygame
from projet_2d.constants import (
    WINDOW_WIDTH, WINDOW_HEIGHT,
    COLOR_BG, COLOR_TEXT, COLOR_ACCENT, COLOR_PANEL, COLOR_PANEL_BORDER,
    COLOR_WHITE, COLOR_MUTED, PLAYER_PANEL_COLORS,
    UI_FONT_SIZE, UI_SMALL_FONT_SIZE, UI_LABEL_FONT_SIZE,
    UI_HEADING_FONT_SIZE, UI_TITLE_FONT_SIZE,
    MENU_PLAYER_CARD_WIDTH, MENU_PLAYER_CARD_HEIGHT, MENU_PLAYER_CARD_GAP,
    MENU_KEY_SIZE, MENU_KEY_ROW_HEIGHT, HUD_PANEL_WIDTH, HUD_PANEL_HEIGHT,
    GameState
)
from projet_2d.model.game_model import GO_MS, GameModel
from projet_2d.view.circuit_view import CircuitView
from projet_2d.view.ui_fonts import load_ui_font


def format_time(ms: int) -> str:
    """Affiche les minutes, secondes et centiemes."""
    minutes, rest = divmod(ms, 60000)
    return f"{minutes}:{rest // 1000:02d},{rest % 1000 // 10:02d}"


class GameView:
    """Gère l'affichage principal du jeu (menus et écran de course)."""

    def __init__(self, screen: pygame.Surface):
        """Initialise la vue principale avec la fenêtre Pygame."""
        self.screen = screen
        self.font = load_ui_font("AtkinsonHyperlegible-Bold.ttf", UI_FONT_SIZE)
        self.small_font = load_ui_font("AtkinsonHyperlegible-Bold.ttf", UI_SMALL_FONT_SIZE)
        self.label_font = load_ui_font("AtkinsonHyperlegible-Bold.ttf", UI_LABEL_FONT_SIZE)
        mono_path = pygame.font.match_font("consolas,dejavusansmono,menlo", bold=True)
        self.counter_font = (pygame.font.Font(mono_path, 20) if mono_path else
                             load_ui_font("AtkinsonHyperlegible-Bold.ttf", 20))
        self.counter_glyphs = {c: self.counter_font.render(c, True, COLOR_WHITE)
                               for c in "0123456789 /:,"}
        self.digit_width = max(self.counter_glyphs[c].get_width() for c in "0123456789")
        self.heading_font = load_ui_font("AtkinsonHyperlegible-Bold.ttf", UI_HEADING_FONT_SIZE)
        self.title_font = load_ui_font("Audiowide-Regular.ttf", UI_TITLE_FONT_SIZE)
        self.muted_color = COLOR_MUTED
        self.circuit_view = CircuitView()
        self.start_shade = pygame.Surface(screen.get_size())
        self.start_shade.fill((10, 5, 16))
        self.start_shade.set_alpha(66)
        self.start_layer = pygame.Surface((540, 230), pygame.SRCALPHA)
        font = load_ui_font("Audiowide-Regular.ttf", 102)
        self.start_glyphs = {}
        colors = [(255, 85, 65), (255, 151, 53), (255, 208, 65), (255, 229, 98)]
        for label, color in zip(("3", "2", "1", "GO!"), colors):
            face = font.render(label, True, color)
            edge = font.render(label, True, (50, 14, 20))
            glyph = pygame.Surface((face.get_width() + 16, face.get_height() + 18), pygame.SRCALPHA)
            glyph.blit(edge, (10, 13))
            for dx, dy in ((-3, 0), (3, 0), (0, -3), (0, 3)):
                glyph.blit(edge, (6 + dx, 6 + dy))
            glyph.blit(face, (6, 6))
            self.start_glyphs[label] = glyph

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
                               393, MENU_PLAYER_CARD_WIDTH, MENU_PLAYER_CARD_HEIGHT)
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
        # Le pied du menu suit la dernière rangée de commandes.
        footer_y = key_rect.bottom + 27
        self._text("ÉCHAP — Quitter le jeu", self.small_font,
                   self.muted_color, (cx, footer_y))

    def _draw_counter(self, value: str, center: tuple[int, int]) -> None:
        """Centre chaque chiffre dans une case fixe, même avec la police de secours."""
        widths = [self.digit_width if c.isdigit() else self.counter_glyphs[c].get_width()
                  for c in value]
        x = center[0] - sum(widths) // 2
        for char, width in zip(value, widths):
            glyph = self.counter_glyphs[char]
            rect = glyph.get_rect(center=(x + width // 2, center[1]))
            self.screen.blit(glyph, rect)
            x += width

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
        panel_gap = 12
        first_panel_x = WINDOW_WIDTH - 2 * (HUD_PANEL_WIDTH + panel_gap)
        info_x = first_panel_x // 2
        self._text(model.circuit.name, self.small_font, COLOR_TEXT, (info_x, 21))
        self._text("ÉCHAP — Retour au menu", self.label_font, self.muted_color, (info_x, 44))
        if model.race is not None:
            for player_id, car in enumerate(model.cars, start=1):
                panel = pygame.Rect(first_panel_x + (player_id - 1) * (HUD_PANEL_WIDTH + panel_gap),
                                    4, HUD_PANEL_WIDTH, HUD_PANEL_HEIGHT)
                color = PLAYER_PANEL_COLORS[player_id - 1]
                self._panel(panel, color, color)
                self._text(f"J{player_id}", self.heading_font, COLOR_WHITE, (panel.x + 22, 32))
                visited = model.race.get_visited_count(player_id)
                total = model.race.checkpoint_count
                laps = model.race.get_completed_laps(player_id)
                duration = model.race.current_lap_ms(player_id)
                caption = "CHRONO"
                last = model.race.last_lap_ms[player_id]
                if last is not None and duration < 2000:
                    self._draw_lap_flag(panel.left + 287, panel.top + 6, duration)
                    caption = f"TOUR {laps}"
                    duration = last
                columns = (
                    ("PASSAGES", f"{visited} / {total}"),
                    ("TOURS", f"{laps} / {model.race.total_laps}"),
                    (caption, format_time(duration)),
                )
                for index, (label, value) in enumerate(columns):
                    x = panel.left + 104 + index * 116
                    self._text(label, self.label_font, COLOR_WHITE, (x, 16))
                    self._draw_counter(value, (x, 43))

        if model.state == GameState.RACING and model.start_signal:
            self._draw_start_countdown(model.start_signal, model.signal_age_ms)

    def _draw_lap_flag(self, x: int, y: int, age_ms: int) -> None:
        """Déploie le damier à côté du numéro du tour qui vient d'être validé."""
        pygame.draw.line(self.screen, COLOR_WHITE, (x, y), (x, y + 15), 2)
        # Le tissu se déroule depuis le mât, puis ondule pendant le rappel du temps.
        width = min(16, 1 + age_ms * 16 // 220)
        for column in range(4):
            left = column * 4
            if left >= width:
                break
            wave = round(column / 3 * 2 * sin(age_ms / 140 + column * 0.6))
            for row in range(3):
                color = COLOR_WHITE if (row + column) % 2 == 0 else COLOR_BG
                square = (x + 1 + left, y + wave + row * 4, min(4, width - left), 4)
                pygame.draw.rect(self.screen, color, square)

    def _draw_start_countdown(self, label: str, age: int) -> None:
        """Anime le signal sur une petite surface pour pouvoir fondre tout le motif."""
        go = label == "GO!"
        if not go:
            self.screen.blit(self.start_shade, (0, 0))

        layer = self.start_layer
        layer.fill((0, 0, 0, 0))
        cx, cy = layer.get_rect().center
        burst = max(0, 1 - age / 300) if go else 0
        for side in (-1, 1):
            for i in range(5):
                x = cx + side * (70 + i * 12)
                y = cy + 28 - i * 5
                length = int(32 + 12 * sin(age / 65 + i) + burst * 55)
                pygame.draw.polygon(layer, (235, 56, 20), [
                    (x, y + 9), (x + side * length, y - 22), (x, y - 8)])
                pygame.draw.polygon(layer, (255, 170, 35), [
                    (x, y + 5), (x + side * length // 2, y - 10), (x, y - 4)])
                travel = (age / 5 + i * 29) % 80
                spark = (int(x + side * travel), int(y - travel / 2 - i * 6))
                pygame.draw.circle(layer, COLOR_ACCENT, spark, 2)

        # Une impulsion breve a chaque changement de chiffre.
        pulse = max(0, 1 - abs(age - 70) / 160)
        scale = 1 + pulse * (0.32 if go else 0.18)
        glyph = pygame.transform.rotozoom(self.start_glyphs[label], 0, scale)
        layer.blit(glyph, glyph.get_rect(center=(cx, cy)))
        opacity = min(1, (GO_MS - age) / 260) if go else 1
        layer.set_alpha(round(255 * opacity))
        self.screen.blit(layer, layer.get_rect(center=self.screen.get_rect().center))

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
            result = f"Arrivée ensemble en {format_time(model.race.elapsed_ms)}"
        else:
            accent = model.cars[model.race.winner - 1].color
            title = "VICTOIRE !"
            result = f"Le joueur {model.race.winner} gagne en {format_time(model.race.elapsed_ms)}"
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

        replay = pygame.Rect(panel.x + 40, panel.y + 344, 272, 50)
        menu = replay.move(288, 0)
        pygame.draw.rect(self.screen, COLOR_ACCENT, replay, border_radius=8)
        self._text("R   Recommencer", self.font, COLOR_BG, replay.center)
        self._panel(menu)
        self._text("ÉCHAP   Retour au menu", self.small_font, COLOR_WHITE, menu.center)
