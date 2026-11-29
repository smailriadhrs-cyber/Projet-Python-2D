# Kart-Engine v2.3
from model.circuit import Circuit
from model.road_tile import RoadTile


class RaceCoordinator:
    """Identifie les zones de checkpoint et suit les passages de chaque joueur."""

    def __init__(self, circuit: Circuit):
        """Regroupe les cases C reliees par un cote en une seule zone."""
        self.checkpoint_ids: dict[tuple[int, int], int] = {}
        self.checkpoint_count: int = 0
        self.visited_checkpoints: dict[int, set[int]] = {1: set(), 2: set()}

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
        checkpoint_id = self.get_checkpoint_id(tile)
        if checkpoint_id is not None:
            self.visited_checkpoints[player_id].add(checkpoint_id)

    def get_visited_count(self, player_id: int) -> int:
        """Retourne le nombre de zones differentes traversees par ce joueur."""
        return len(self.visited_checkpoints[player_id])
