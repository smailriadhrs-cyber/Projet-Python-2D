import pygame
from constants import (
    WINDOW_WIDTH, WINDOW_HEIGHT,
    COLOR_BG, COLOR_TEXT, COLOR_ACCENT, COLOR_PANEL, COLOR_PANEL_BORDER,
    GameState
)
from model.game_model import GameModel
from view.circuit_view import CircuitView


class GameView:
    """Gère l'affichage principal du jeu (menus et écran de course)."""

    def __init__(self, screen: pygame.Surface):
        """Initialise la vue principale avec la fenêtre Pygame."""
        self.screen = screen
        self.font = pygame.font.SysFont("Arial", 24)
        self.circuit_view = CircuitView()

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
        """Affiche le menu principal."""
        cx = WINDOW_WIDTH // 2

        title_surf = self.font.render(
            "Jeu de course 2D", True, COLOR_ACCENT)
        self.screen.blit(title_surf, title_surf.get_rect(center=(cx, 160)))

        circuit_rect = pygame.Rect(cx - 210, 202, 420, 56)
        pygame.draw.rect(self.screen, COLOR_PANEL, circuit_rect, border_radius=8)
        pygame.draw.rect(self.screen, COLOR_PANEL_BORDER,
                         circuit_rect, 2, border_radius=8)

        # Les fleches indiquent les deux sens de selection au clavier.
        arrow_y = circuit_rect.centery
        pygame.draw.polygon(self.screen, COLOR_ACCENT, [
            (circuit_rect.left - 38, arrow_y),
            (circuit_rect.left - 20, arrow_y - 12),
            (circuit_rect.left - 20, arrow_y + 12),
        ])
        pygame.draw.polygon(self.screen, COLOR_ACCENT, [
            (circuit_rect.right + 38, arrow_y),
            (circuit_rect.right + 20, arrow_y - 12),
            (circuit_rect.right + 20, arrow_y + 12),
        ])

        circuit_surf = self.font.render(
            model.get_selected_circuit_name(), True, COLOR_TEXT)
        self.screen.blit(circuit_surf, circuit_surf.get_rect(center=circuit_rect.center))

        controls_surf = self.font.render(
            "Appuyer sur les flèches pour choisir un circuit", True, COLOR_TEXT)
        self.screen.blit(controls_surf, controls_surf.get_rect(center=(cx, 280)))

        options = [("JOUER (Enter)", GameState.RACING),
                   ("QUITTER (Escape)", None)]
        for i, (label, _) in enumerate(options):
            y = 350 + i * 80
            rect = pygame.Rect(cx - 140, y - 25, 280, 50)
            pygame.draw.rect(self.screen, COLOR_PANEL, rect, border_radius=8)
            pygame.draw.rect(self.screen, COLOR_PANEL_BORDER,
                             rect, 2, border_radius=8)
            text_surf = self.font.render(
                label, True, COLOR_ACCENT if i == 0 else COLOR_TEXT)
            self.screen.blit(text_surf, text_surf.get_rect(center=rect.center))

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

        menu_hint = self.font.render("Echap : retour au menu", True, COLOR_TEXT)
        self.screen.blit(menu_hint, (16, 16))

        if model.race is not None:
            for player_id, car in enumerate(model.cars, start=1):
                visited = model.race.get_visited_count(player_id)
                total = model.race.checkpoint_count
                checkpoint_text = self.font.render(
                    f"J{player_id} : checkpoints {visited}/{total}", True, car.color)
                player_x = 370 + (player_id - 1) * 300
                self.screen.blit(checkpoint_text, (player_x, 4))

                laps = model.race.get_completed_laps(player_id)
                lap_text = self.font.render(
                    f"Tours termines : {laps}/{model.race.total_laps}", True, car.color)
                self.screen.blit(lap_text, (player_x, 32))

    def _draw_result(self, model: GameModel) -> None:
        """Affiche le resultat au-dessus du circuit fige."""
        if model.race is None:
            return

        shade = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.SRCALPHA)
        shade.fill((0, 0, 0, 160))
        self.screen.blit(shade, (0, 0))
        panel = pygame.Rect(0, 0, 580, 220)
        panel.center = (WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2)
        pygame.draw.rect(self.screen, COLOR_PANEL, panel, border_radius=12)
        pygame.draw.rect(self.screen, COLOR_ACCENT, panel, 2, border_radius=12)

        if model.race.is_draw:
            result = "Egalite !"
        else:
            result = f"Le joueur {model.race.winner} gagne !"
        lines = [
            (result, COLOR_ACCENT),
            (f"Course terminee : {model.race.total_laps} tours", COLOR_TEXT),
            ("Entree ou Echap : retour au menu", COLOR_TEXT),
        ]
        for index, (text, color) in enumerate(lines):
            surface = self.font.render(text, True, color)
            center = (panel.centerx, panel.top + 55 + index * 55)
            self.screen.blit(surface, surface.get_rect(center=center))
