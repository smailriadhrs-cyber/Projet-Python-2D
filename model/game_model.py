from constants import (
    GameState,
    COLOR_CAR_P1,
    COLOR_CAR_P2,
    TILE_SIZE,
)
from model.car import Car
from model.circuit import Circuit
from model.race_coordinator import RaceCoordinator


class GameModel:
    """Contient l'etat global du jeu : ecran courant, circuit et voitures."""

    def __init__(self):
        """Initialise le modele sur le menu principal sans circuit charge."""
        self.state: str = GameState.MENU
        self.circuit: Circuit | None = None
        self.race: RaceCoordinator | None = None
        self.cars: list[Car] = []
        self.circuit_names: list[str] = Circuit.get_available_circuits()
        self.selected_circuit_index: int = 0

    def get_selected_circuit_name(self) -> str:
        """Retourne le nom du circuit selectionne dans le menu."""
        return self.circuit_names[self.selected_circuit_index]

    def change_circuit_selection(self, direction: int) -> None:
        """Selectionne le circuit suivant (1) ou precedent (-1), en boucle."""
        self.selected_circuit_index = (
            self.selected_circuit_index + direction
        ) % len(self.circuit_names)

    def load_circuit(self) -> None:
        """Charge le circuit selectionne et cree les deux voitures au depart."""
        self.circuit = Circuit.create_by_name(self.get_selected_circuit_name())
        self.race = RaceCoordinator(self.circuit)
        self.spawn_cars()

    def spawn_cars(self) -> None:
        """Cree les deux voitures aux positions de depart 1 et 2 du circuit."""
        starts = self.circuit.get_start_positions()

        p1_x, p1_y = starts.get(
            1, (6.5 * TILE_SIZE, 9.5 * TILE_SIZE)
        )
        p2_x, p2_y = starts.get(
            2, (6.5 * TILE_SIZE, 10.5 * TILE_SIZE)
        )

        self.cars = [
            Car(
                p1_x,
                p1_y,
                start_angle=90.0,
                color=COLOR_CAR_P1,
            ),
            Car(
                p2_x,
                p2_y,
                start_angle=90.0,
                color=COLOR_CAR_P2,
            ),
        ]

    def handle_car_collisions(self) -> None:
        """Verifie et resout les collisions entre toutes les paires de voitures."""
        nb_cars = len(self.cars)

        for i in range(nb_cars):
            for j in range(i + 1, nb_cars):
                self.cars[i].resolve_collision(self.cars[j])

    def update(self) -> None:
        """Met a jour les voitures, les collisions et la fin de course."""
        if (
            self.state != GameState.RACING
            or self.circuit is None
            or self.race is None
        ):
            return

        for player_id, car in enumerate(self.cars, start=1):
            tile = self.circuit.get_tile_at_pixel(car.x, car.y)
            self.race.update_finish(player_id, tile)

            if tile.is_void():
                car.reset_to_checkpoint()
                continue

            if tile.is_checkpoint():
                car.save_checkpoint(tile)
                self.race.record_checkpoint(player_id, tile)

            if tile.is_boost():
                car.apply_boost()

            car.update_position(tile)

        self.handle_car_collisions()

        if self.race.check_race_end():
            self.state = GameState.FINISHED