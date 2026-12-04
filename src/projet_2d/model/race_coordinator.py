# Kart-Engine v2.3
from projet_2d.model.circuit import Circuit
from projet_2d.model.road_tile import RoadTile


class RaceCoordinator:
    """Suit les checkpoints, les tours et le resultat de la course."""

    def __init__(self, circuit: Circuit):
        """Regroupe les cases C reliees par un cote en une seule zone."""
        self.checkpoint_ids: dict[tuple[int, int], int] = {}
        self.checkpoint_count: int = 0
        self.visited_checkpoints: dict[int, set[int]] = {1: set(), 2: set()}
        self.completed_laps: dict[int, int] = {1: 0, 2: 0}
        self.elapsed_ms = 0
        self.lap_start_ms = {1: 0, 2: 0}
        self.last_lap_ms: dict[int, int | None] = {1: None, 2: None}
        self.was_on_finish: dict[int, bool] = {1: False, 2: False}
        self.total_laps: int = circuit.total_laps
        self.winner: int | None = None
        self.is_draw: bool = False

        tiles = circuit.get_tiles_by_block("checkpoint")
        positions = {(tile.col, tile.row) for tile in tiles}

        for tile in tiles:
            position = (tile.col, tile.row)
            if position in self.checkpoint_ids:
                continue

            self.checkpoint_count += 1
            self.checkpoint_ids[position] = self.checkpoint_count
            pending = [position]

            # Explore les voisins pour donner le meme numero a toute la zone.
            while pending:
                col, row = pending.pop()
                neighbors = (
                    (col - 1, row), (col + 1, row),
                    (col, row - 1), (col, row + 1),
                )
                for neighbor in neighbors:
                    if neighbor in positions and neighbor not in self.checkpoint_ids:
                        self.checkpoint_ids[neighbor] = self.checkpoint_count
                        pending.append(neighbor)

    def get_checkpoint_id(self, tile: RoadTile) -> int | None:
        """Retourne le numero de la zone a cette position, ou None hors checkpoint."""
        return self.checkpoint_ids.get((tile.col, tile.row))

    def record_checkpoint(self, player_id: int, tile: RoadTile) -> None:
        """Memorise la zone traversee sans compter les passages repetes."""
        if self.winner is not None or self.is_draw:
            return
        checkpoint_id = self.get_checkpoint_id(tile)
        if checkpoint_id is not None:
            self.visited_checkpoints[player_id].add(checkpoint_id)

    def get_visited_count(self, player_id: int) -> int:
        """Retourne le nombre de zones differentes traversees par ce joueur."""
        return len(self.visited_checkpoints[player_id])

    def update_finish(self, player_id: int, tile: RoadTile) -> bool:
        """Observe chaque case et renvoie True si l'entree sur l'arrivee valide un tour."""
        if self.winner is not None or self.is_draw:
            return False
        on_finish = tile.is_finish()
        entering_finish = on_finish and not self.was_on_finish[player_id]
        self.was_on_finish[player_id] = on_finish

        if not entering_finish:
            return False
        if self.checkpoint_count == 0 or self.get_visited_count(player_id) != self.checkpoint_count:
            return False

        self.last_lap_ms[player_id] = self.current_lap_ms(player_id)
        self.lap_start_ms[player_id] = self.elapsed_ms
        self.completed_laps[player_id] += 1
        self.visited_checkpoints[player_id].clear()
        return True

    def get_completed_laps(self, player_id: int) -> int:
        """Retourne le nombre de tours termines par ce joueur."""
        return self.completed_laps[player_id]

    def current_lap_ms(self, player_id: int) -> int:
        """Temps depuis le dernier tour valide de ce joueur, ou depuis GO."""
        return self.elapsed_ms - self.lap_start_ms[player_id]

    def check_race_end(self) -> bool:
        """Determine le resultat apres la mise a jour des deux joueurs."""
        if self.winner is not None or self.is_draw:
            return True

        finished_players = [
            player_id for player_id, laps in self.completed_laps.items()
            if laps >= self.total_laps
        ]
        if len(finished_players) == 2:
            # Une arrivee dans la meme mise a jour ne favorise aucun joueur.
            self.is_draw = True
        elif len(finished_players) == 1:
            self.winner = finished_players[0]

        return bool(finished_players)
