# Kart-Engine v2.3
import pygame
import sys
from projet_2d.constants import (
    WINDOW_WIDTH, WINDOW_HEIGHT, FPS,
    GameState
)
from projet_2d.model.game_model import GameModel
from projet_2d.view.game_view import GameView
from projet_2d.controller.input_handler import InputHandler


class GameController:

    def __init__(self):
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        self.clock = pygame.time.Clock()
        self.model = GameModel()
        self.view = GameView(self.screen)
        self.input_handler = InputHandler()
        self.running = True

    def run(self) -> None:
        while self.running:
            self.handle_events()
            self.update()
            self.render()
            self.clock.tick(FPS)

    def handle_events(self) -> None:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.quit()

            elif event.type == pygame.KEYDOWN:
                self.handle_keydown(event.key)

    def handle_keydown(self, key: int) -> None:

        state = self.model.state

        if state == GameState.MENU:
            self.handle_menu_key(key)
        elif state == GameState.RACING and key == pygame.K_ESCAPE:
            self.model.return_to_menu()
        elif state == GameState.FINISHED:
            if key == pygame.K_r:
                self.start_race()
            elif key in (pygame.K_ESCAPE, pygame.K_RETURN):
                self.model.return_to_menu()

    def start_race(self) -> None:
        """Replace les joueurs au départ du circuit sélectionné et relance le décompte."""
        self.model.load_circuit()
        self.model.begin_start(pygame.time.get_ticks())

    def handle_menu_key(self, key: int) -> None:
        if key == pygame.K_RETURN:
            self.start_race()
        elif key == pygame.K_ESCAPE:
            self.quit()
        elif key == pygame.K_LEFT:
            self.model.change_circuit_selection(-1)
        elif key == pygame.K_RIGHT:
            self.model.change_circuit_selection(1)

    def update(self) -> None:
        """Lit les commandes des deux joueurs et met a jour le modele."""
        if self.model.state != GameState.RACING:
            return

        self.model.update_start(pygame.time.get_ticks())
        if self.model.waiting_for_go:
            return

        players_inputs = self.input_handler.get_inputs()
        for car, player_input in zip(self.model.cars, players_inputs):
            tile = self.model.circuit.get_tile_at_pixel(car.x, car.y)
            self.apply_input(car, player_input, tile.traction)

        self.model.update()

    def apply_input(self, car, player_input, traction: float = 1.0) -> None:
        """Applique les commandes d'un joueur sur sa voiture selon la traction du sol."""
        if player_input['accelerate']:
            car.accelerate(traction)
        if player_input['brake']:
            car.brake(traction)
        if player_input['left']:
            car.turn_left()
        if player_input['right']:
            car.turn_right()
            
    def render(self) -> None:
        self.view.draw(self.model)

    def quit(self) -> None:
        self.running = False
        pygame.quit()
        sys.exit()
