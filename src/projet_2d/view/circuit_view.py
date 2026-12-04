import pygame
from projet_2d.constants import TILE_SIZE, COLOR_BG
from projet_2d.model.circuit import Circuit
from projet_2d.model.road_tile import RoadTile

TERRAIN_COLORS: dict[str, tuple[int, int, int]] = {
    "road": (70, 72, 82),
    "grass": (55, 145, 65),
    "dirt": (148, 96, 52),
    "ice": (165, 222, 248),
    "void": COLOR_BG,
}

BOOST_ANGLES: dict[str, int] = {
    "right": 0,
    "up": 90,
    "left": 180,
    "down": -90,
}

TRACK_TERRAINS: set[str] = {"road", "dirt", "ice"}


class CircuitView:
    """Gère le rendu graphique détaillé, optimisé et animé d'un circuit avec Pygame."""

    def __init__(self):
        """Initialise les caches de sprites, de polices, de circuits et d'animations."""
        self._sprite_cache: dict[tuple[str, str | None, int], pygame.Surface] = {}
        self._boost_frame_cache: dict[tuple[str, int, int], pygame.Surface] = {}
        self._circuit_cache: dict[tuple[str, int, int, int], tuple[pygame.Surface, list[RoadTile]]] = {}
        self._font_cache: dict[int, pygame.font.Font] = {}

    def _get_font(self, size: int) -> pygame.font.Font:
        """Retourne une police Pygame mise en cache pour une taille donnée."""
        if size not in self._font_cache:
            if not pygame.font.get_init():
                pygame.font.init()
            self._font_cache[size] = pygame.font.SysFont("arial", size, bold=True)
        return self._font_cache[size]

    def _draw_terrain_texture(self, surface: pygame.Surface, terrain: str, tile_size: int) -> None:
        """Dessine la couleur de base et un motif procédural selon le type de terrain."""
        color = TERRAIN_COLORS.get(terrain, COLOR_BG)
        surface.fill(color)

        if terrain == "void":
            return

        if terrain == "road":
            speckle_light = (82, 84, 95)
            speckle_dark = (58, 60, 68)
            for rx, ry, col in (
                (0.20, 0.25, speckle_light),
                (0.75, 0.30, speckle_dark),
                (0.45, 0.65, speckle_light),
                (0.80, 0.78, speckle_dark),
                (0.25, 0.80, speckle_dark),
            ):
                pygame.draw.circle(surface, col, (int(tile_size * rx), int(tile_size * ry)), 2)

        elif terrain == "grass":
            blade_color = (38, 118, 48)
            highlight = (78, 172, 86)
            for rx, ry in ((0.25, 0.35), (0.72, 0.28), (0.50, 0.72), (0.22, 0.80), (0.78, 0.78)):
                x, y = int(tile_size * rx), int(tile_size * ry)
                pygame.draw.line(surface, blade_color, (x, y), (x - 3, y - 6), 2)
                pygame.draw.line(surface, highlight, (x, y), (x + 3, y - 5), 2)

        elif terrain == "dirt":
            pebble_dark = (118, 74, 38)
            pebble_light = (176, 124, 76)
            for rx, ry, r, col in (
                (0.24, 0.26, 3, pebble_dark),
                (0.68, 0.22, 2, pebble_light),
                (0.48, 0.54, 4, pebble_dark),
                (0.76, 0.70, 3, pebble_dark),
                (0.26, 0.76, 2, pebble_light),
            ):
                pygame.draw.circle(surface, col, (int(tile_size * rx), int(tile_size * ry)), r)

        elif terrain == "ice":
            shine = (225, 248, 255)
            pygame.draw.line(
                surface,
                shine,
                (int(tile_size * 0.15), int(tile_size * 0.45)),
                (int(tile_size * 0.45), int(tile_size * 0.15)),
                3,
            )
            pygame.draw.line(
                surface,
                shine,
                (int(tile_size * 0.35), int(tile_size * 0.82)),
                (int(tile_size * 0.82), int(tile_size * 0.35)),
                2,
            )
            pygame.draw.line(
                surface,
                (195, 238, 252),
                (int(tile_size * 0.55), int(tile_size * 0.88)),
                (int(tile_size * 0.88), int(tile_size * 0.55)),
                2,
            )

        border_color = tuple(max(0, c - 18) for c in color)
        pygame.draw.rect(surface, border_color, surface.get_rect(), 1)

    def _draw_static_block_overlay(
        self,
        surface: pygame.Surface,
        block: str | None,
        tile_size: int,
    ) -> None:
        """Dessine les blocs spéciaux statiques (arrivée, checkpoints, départs)."""
        if block is None or block == "boost":
            return

        if block == "finish":
            square = tile_size // 4
            for r in range(4):
                for c in range(4):
                    color = (245, 245, 245) if (r + c) % 2 == 0 else (25, 25, 30)
                    pygame.draw.rect(surface, color, (c * square, r * square, square, square))
            pygame.draw.rect(surface, (200, 200, 200), surface.get_rect(), 1)

        elif block == "checkpoint":
            margin = max(6, tile_size // 8)
            rect = pygame.Rect(margin, margin, tile_size - 2 * margin, tile_size - 2 * margin)
            pygame.draw.rect(surface, (0, 215, 255), rect, width=3, border_radius=6)
            label = self._get_font(tile_size // 2).render("C", True, (0, 215, 255))
            surface.blit(label, label.get_rect(center=(tile_size // 2, tile_size // 2)))

        elif block in ("start_1", "start_2"):
            margin = max(6, tile_size // 8)
            is_p1 = block == "start_1"
            color = (235, 75, 75) if is_p1 else (75, 145, 250)
            text = "1" if is_p1 else "2"

            rect = pygame.Rect(margin, margin, tile_size - 2 * margin, tile_size - 2 * margin)
            pygame.draw.rect(surface, color, rect, width=3, border_radius=4)
            label = self._get_font(tile_size // 2).render(text, True, color)
            surface.blit(label, label.get_rect(center=(tile_size // 2, tile_size // 2)))

    def _get_boost_frame(self, direction: str, phase: int, tile_size: int = TILE_SIZE) -> pygame.Surface:
        """Retourne l'image animée d'un bloc boost pour une direction et une phase (0..2)."""
        key = (direction, phase, tile_size)
        if key not in self._boost_frame_cache:
            overlay = pygame.Surface((tile_size, tile_size), pygame.SRCALPHA)
            margin = max(6, tile_size // 10)
            pad_rect = pygame.Rect(margin, margin, tile_size - 2 * margin, tile_size - 2 * margin)

            border_col = (255, 220, 60) if phase == 1 else (255, 170, 0)
            pygame.draw.rect(overlay, (40, 42, 52, 235), pad_rect, border_radius=8)
            pygame.draw.rect(overlay, border_col, pad_rect, width=2, border_radius=8)

            # 3 chevrons avec vague lumineuse qui avance dans le sens du boost
            cy = tile_size // 2
            y_top = int(tile_size * 0.27)
            y_bot = int(tile_size * 0.73)
            offsets = (0.20, 0.40, 0.60)
            for idx, offset_x in enumerate(offsets):
                if idx == phase:
                    col = (255, 245, 110)
                    width = 4
                elif (idx + 1) % 3 == phase:
                    col = (255, 165, 20)
                    width = 3
                else:
                    col = (180, 95, 15)
                    width = 3

                x0 = int(tile_size * offset_x)
                x1 = int(tile_size * (offset_x + 0.16))
                pygame.draw.lines(overlay, col, False, [(x0, y_top), (x1, cy), (x0, y_bot)], width)

            angle = BOOST_ANGLES.get(direction, 0)
            if angle != 0:
                overlay = pygame.transform.rotate(overlay, angle)
            self._boost_frame_cache[key] = overlay

        return self._boost_frame_cache[key]

    def _draw_grass_decoration(
        self,
        surface: pygame.Surface,
        col_idx: int,
        row_idx: int,
        tile_size: int,
    ) -> None:
        """Ajoute des décorations procédurales discrètes sur certaines cases d'herbe."""
        seed = (col_idx * 17 + row_idx * 31) % 10
        x = col_idx * tile_size
        y = row_idx * tile_size

        if seed in (0, 5):
            # Petit arbre/buisson vu du dessus avec ombre douce
            cx = x + int(tile_size * (0.34 if seed == 0 else 0.66))
            cy = y + int(tile_size * (0.38 if (col_idx + row_idx) % 2 == 0 else 0.62))
            r = max(7, tile_size // 6)
            pygame.draw.circle(surface, (35, 95, 42), (cx + 2, cy + 3), r)
            pygame.draw.circle(surface, (30, 110, 42), (cx, cy), r)
            pygame.draw.circle(surface, (48, 148, 58), (cx - 2, cy - 2), int(r * 0.72))
            pygame.draw.circle(surface, (82, 182, 86), (cx - 3, cy - 3), max(2, int(r * 0.35)))

        elif seed == 2:
            # Petite pile de 2 pneus décoratifs dans un coin de la case
            base_x = x + int(tile_size * 0.68)
            base_y = y + int(tile_size * 0.32)
            r = max(5, tile_size // 10)
            for dx, dy, rim_col in ((0, 0, (220, 55, 55)), (-r - 2, r - 1, (235, 235, 235))):
                pygame.draw.circle(surface, (30, 32, 36), (base_x + dx, base_y + dy), r)
                pygame.draw.circle(surface, rim_col, (base_x + dx, base_y + dy), max(2, r - 3), 2)

        elif seed in (4, 8):
            # Quelques fleurs discrètes dans l'herbe
            flower_colors = ((245, 225, 85), (245, 245, 245), (240, 120, 140))
            for idx, (rx, ry) in enumerate(((0.28, 0.65), (0.62, 0.72), (0.45, 0.28))):
                fx = x + int(tile_size * rx)
                fy = y + int(tile_size * ry)
                pygame.draw.circle(surface, flower_colors[(seed + idx) % 3], (fx, fy), 2)

    def _draw_curb_edge(
        self,
        surface: pygame.Surface,
        x: int,
        y: int,
        side: str,
        tile_size: int,
        thickness: int = 4,
    ) -> None:
        """Dessine une bordure rouge/blanche (vibreur) le long d'un bord de case."""
        segments = 4
        seg_len = tile_size // segments
        for i in range(segments):
            color = (225, 50, 50) if i % 2 == 0 else (245, 245, 245)
            length = seg_len if i < segments - 1 else tile_size - i * seg_len
            if side == "top":
                rect = (x + i * seg_len, y, length, thickness)
            elif side == "bottom":
                rect = (x + i * seg_len, y + tile_size - thickness, length, thickness)
            elif side == "left":
                rect = (x, y + i * seg_len, thickness, length)
            else:
                rect = (x + tile_size - thickness, y + i * seg_len, thickness, length)
            pygame.draw.rect(surface, color, rect)

    def _draw_solid_edge(
        self,
        surface: pygame.Surface,
        x: int,
        y: int,
        side: str,
        tile_size: int,
        color: tuple[int, int, int] = (240, 240, 240),
        thickness: int = 3,
    ) -> None:
        """Dessine un trait continu le long d'un bord de case."""
        if side == "top":
            rect = (x, y, tile_size, thickness)
        elif side == "bottom":
            rect = (x, y + tile_size - thickness, tile_size, thickness)
        elif side == "left":
            rect = (x, y, thickness, tile_size)
        else:
            rect = (x + tile_size - thickness, y, thickness, tile_size)
        pygame.draw.rect(surface, color, rect)

    def _draw_dashed_shared_edge(
        self,
        surface: pygame.Surface,
        x: int,
        y: int,
        side: str,
        tile_size: int,
        color: tuple[int, int, int] = (230, 230, 235),
        thickness: int = 2,
    ) -> None:
        """Dessine un trait en pointillés sur la frontière entre deux surfaces de piste."""
        dash_len = 8
        step = 16
        for offset in range(4, tile_size - 4, step):
            seg = min(dash_len, tile_size - offset)
            if side == "bottom":
                rect = (x + offset, y + tile_size - thickness // 2, seg, thickness)
            else:
                rect = (x + tile_size - thickness // 2, y + offset, thickness, seg)
            pygame.draw.rect(surface, color, rect)

    def _draw_terrain_borders(
        self,
        surface: pygame.Surface,
        circuit: Circuit,
        tile: RoadTile,
        col_idx: int,
        row_idx: int,
        tile_size: int,
    ) -> None:
        """Dessine les traits de séparation entre les terrains différents."""
        if tile.terrain == "void":
            return

        x = col_idx * tile_size
        y = row_idx * tile_size
        neighbors = (
            ("top", circuit.get_tile(col_idx, row_idx - 1)),
            ("bottom", circuit.get_tile(col_idx, row_idx + 1)),
            ("left", circuit.get_tile(col_idx - 1, row_idx)),
            ("right", circuit.get_tile(col_idx + 1, row_idx)),
        )

        for side, neighbor in neighbors:
            if neighbor.terrain == tile.terrain:
                continue

            if neighbor.terrain == "void":
                self._draw_curb_edge(surface, x, y, side, tile_size)
            elif tile.terrain in TRACK_TERRAINS and neighbor.terrain == "grass":
                self._draw_solid_edge(surface, x, y, side, tile_size)
            elif (
                side in ("right", "bottom")
                and tile.terrain in TRACK_TERRAINS
                and neighbor.terrain in TRACK_TERRAINS
                and tile.block != "finish"
                and neighbor.block != "finish"
            ):
                self._draw_dashed_shared_edge(surface, x, y, side, tile_size)

    def _get_static_tile_sprite(self, tile: RoadTile, tile_size: int = TILE_SIZE) -> pygame.Surface:
        """Retourne la surface Pygame statique d'une case (avec mise en cache)."""
        static_block = None if tile.block == "boost" else tile.block
        key = (tile.terrain, static_block, tile_size)
        if key not in self._sprite_cache:
            surface = pygame.Surface((tile_size, tile_size))
            self._draw_terrain_texture(surface, tile.terrain, tile_size)
            self._draw_static_block_overlay(surface, static_block, tile_size)
            self._sprite_cache[key] = surface
        return self._sprite_cache[key]

    def _get_prerendered_circuit(
        self,
        circuit: Circuit,
        tile_size: int = TILE_SIZE,
    ) -> tuple[pygame.Surface, list[RoadTile]]:
        """Pré-rend l'ensemble statique du circuit sur une unique Surface mise en cache."""
        cache_key = (circuit.name, circuit.rows, circuit.cols, tile_size)
        if cache_key not in self._circuit_cache:
            surface = pygame.Surface((circuit.cols * tile_size, circuit.rows * tile_size))
            boost_tiles: list[RoadTile] = []

            # 1. Terrains, blocs statiques et décorations sur l'herbe
            for row_idx, row in enumerate(circuit.grid):
                for col_idx, tile in enumerate(row):
                    sprite = self._get_static_tile_sprite(tile, tile_size)
                    surface.blit(sprite, (col_idx * tile_size, row_idx * tile_size))
                    if tile.terrain == "grass" and tile.block is None:
                        self._draw_grass_decoration(surface, col_idx, row_idx, tile_size)
                    if tile.is_boost():
                        boost_tiles.append(tile)

            # 2. Traits de séparation et vibreurs entre terrains
            for row_idx, row in enumerate(circuit.grid):
                for col_idx, tile in enumerate(row):
                    self._draw_terrain_borders(surface, circuit, tile, col_idx, row_idx, tile_size)

            self._circuit_cache[cache_key] = (surface, boost_tiles)

        return self._circuit_cache[cache_key]

    def draw(self, screen: pygame.Surface, circuit: Circuit) -> None:
        """Affiche le circuit pré-rendu puis les boosts animés par-dessus."""
        static_surface, boost_tiles = self._get_prerendered_circuit(circuit, TILE_SIZE)
        screen.blit(static_surface, (0, 0))

        phase = (pygame.time.get_ticks() // 180) % 3
        for tile in boost_tiles:
            boost_sprite = self._get_boost_frame(tile.direction, phase, TILE_SIZE)
            screen.blit(boost_sprite, (tile.col * TILE_SIZE, tile.row * TILE_SIZE))
