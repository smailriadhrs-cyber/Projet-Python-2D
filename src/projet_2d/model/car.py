import pygame
import math
from projet_2d.constants import (
    CAR_ACCELERATION, CAR_BRAKE, CAR_MAX_SPEED, CAR_MAX_REVERSE_SPEED,
    CAR_TURN_SPEED, CAR_AIR_FRICTION, CAR_GRIP_FACTOR,
    CAR_DRIFT_FRICTION_FACTOR, CAR_DRIFT_SLOWDOWN_FACTOR,
    CAR_BOOST_ACCELERATION, CAR_BOOST_MAX_SPEED,
    CAR_COLLISION_RADIUS, CAR_BOUNCE,
    CAR_WIDTH, CAR_HEIGHT, TILE_SIZE
)
from projet_2d.model.road_tile import RoadTile

class Car:
    """Represente une voiture, sa physique 2D (avec drift) et son affichage."""

    def __init__(
        self,
        start_x: float,
        start_y: float,
        start_angle: float = 90.0,
        color: tuple[int, int, int] = (220, 40, 40)
    ):
        """Place la voiture a sa position de depart en pixels avec sa couleur."""
        self.x: float = start_x
        self.y: float = start_y
        self.vx: float = 0.0
        self.vy: float = 0.0
        self.speed: float = 0.0
        self.angle: float = start_angle
        self.is_drifting: bool = False
        self.brake_light_timer: int = 0
        self.boost_timer: int = 0
        self.drift_marks: list[tuple[float, float, int]] = []
        self.checkpoint_x: float = start_x
        self.checkpoint_y: float = start_y
        self.checkpoint_angle: float = start_angle
        self.color = color
        self.sprite = self.build_sprite()
    def get_forward_vector(self) -> tuple[float, float]:
        """Retourne le vecteur unitaire pointe vers l'avant de la voiture."""
        rad = math.radians(self.angle)
        return -math.sin(rad), math.cos(rad)
    def get_lateral_vector(self) -> tuple[float, float]:
        """Retourne le vecteur unitaire perpendiculaire a la voiture."""
        rad = math.radians(self.angle)
        return math.cos(rad), math.sin(rad)

    def accelerate(self, traction: float = 1.0) -> None:
        """Accelere selon la traction du terrain sans couper un eventuel boost."""
        current_speed = math.hypot(self.vx, self.vy)
        if current_speed >= CAR_MAX_SPEED:
            return

        fx, fy = self.get_forward_vector()
        self.vx += fx * CAR_ACCELERATION * traction
        self.vy += fy * CAR_ACCELERATION * traction

        new_speed = math.hypot(self.vx, self.vy)
        if new_speed > CAR_MAX_SPEED:
            ratio = CAR_MAX_SPEED / new_speed
            self.vx *= ratio
            self.vy *= ratio
    def brake(self, traction: float = 1.0) -> None:
        """Freine puis recule selon la traction du terrain jusqu'a la vitesse max arriere."""
        self.brake_light_timer = 4
        fx, fy = self.get_forward_vector()
        self.vx -= fx * CAR_BRAKE * traction
        self.vy -= fy * CAR_BRAKE * traction

        v_forward = self.vx * fx + self.vy * fy
        if v_forward < CAR_MAX_REVERSE_SPEED:
            diff = CAR_MAX_REVERSE_SPEED - v_forward
            self.vx += fx * diff
            self.vy += fy * diff
    def apply_boost(self) -> None:
        """Donne un bonus d'acceleration lorsque la voiture passe sur un bloc boost."""
        self.boost_timer = 15
        fx, fy = self.get_forward_vector()
        self.vx += fx * CAR_BOOST_ACCELERATION
        self.vy += fy * CAR_BOOST_ACCELERATION

        total_speed = math.hypot(self.vx, self.vy)
        if total_speed > CAR_BOOST_MAX_SPEED:
            ratio = CAR_BOOST_MAX_SPEED / total_speed
            self.vx *= ratio
            self.vy *= ratio
    def save_checkpoint(self, tile: RoadTile) -> None:
        """Enregistre le centre de la case checkpoint comme point de reapparition."""
        self.checkpoint_x = (tile.col + 0.5) * TILE_SIZE
        self.checkpoint_y = (tile.row + 0.5) * TILE_SIZE
        self.checkpoint_angle = self.angle

    def reset_to_checkpoint(self) -> None:
        """Teleporte la voiture au dernier checkpoint avec une vitesse nulle."""
        self.brake_light_timer = 0
        self.boost_timer = 0
        self.x = self.checkpoint_x
        self.y = self.checkpoint_y
        self.angle = self.checkpoint_angle
        self.vx = 0.0
        self.vy = 0.0
        self.speed = 0.0
        self.is_drifting = False
        self.drift_marks.clear()
    def update_drift_marks(self) -> None:
        """Met a jour la duree de vie des traces de pneus et en ajoute en derapage."""
        self.drift_marks = [
            (mx, my, ttl - 1) for mx, my, ttl in self.drift_marks if ttl > 1
        ]

        if not self.is_drifting:
            return

        fx, fy = self.get_forward_vector()
        lx, ly = self.get_lateral_vector()

        rear_x = self.x - fx * (CAR_HEIGHT * 0.25)
        rear_y = self.y - fy * (CAR_HEIGHT * 0.25)
        half_width = CAR_WIDTH * 0.4

        left_wheel = (rear_x - lx * half_width, rear_y - ly * half_width, 60)
        right_wheel = (rear_x + lx * half_width, rear_y + ly * half_width, 60)
        self.drift_marks.append(left_wheel)
        self.drift_marks.append(right_wheel)
    def turn_left(self) -> None:
        """Fait tourner la voiture a gauche si elle est en mouvement."""
        if math.hypot(self.vx, self.vy) < 0.05:
            return
        fx, fy = self.get_forward_vector()
        v_forward = self.vx * fx + self.vy * fy
        direction = 1 if v_forward >= 0 else -1
        self.angle -= CAR_TURN_SPEED * direction
    def turn_right(self) -> None:
        """Fait tourner la voiture a droite si elle est en mouvement."""
        if math.hypot(self.vx, self.vy) < 0.05:
            return
        fx, fy = self.get_forward_vector()
        v_forward = self.vx * fx + self.vy * fy
        direction = 1 if v_forward >= 0 else -1
        self.angle += CAR_TURN_SPEED * direction

    def apply_air_friction(self) -> None:
        """Reduit la vitesse proportionnellement aux frottements de l'air."""
        self.vx *= (1 - CAR_AIR_FRICTION)
        self.vy *= (1 - CAR_AIR_FRICTION)
        if math.hypot(self.vx, self.vy) < 0.02:
            self.vx = 0.0
            self.vy = 0.0

    def update_position(self, tile: RoadTile) -> None:
        """Met a jour le derapage, la vitesse et la position selon le terrain courant."""
        if self.brake_light_timer > 0:
            self.brake_light_timer -= 1
        if self.boost_timer > 0:
            self.boost_timer -= 1
        self.apply_air_friction()

        fx, fy = self.get_forward_vector()
        lx, ly = self.get_lateral_vector()

        v_forward = self.vx * fx + self.vy * fy
        v_lateral = self.vx * lx + self.vy * ly
        total_speed = math.hypot(self.vx, self.vy)

        # Calcul de l'ecart angulaire (en degres) entre capot et vitesse
        if total_speed > 0.05:
            slip_angle = math.degrees(math.atan2(abs(v_lateral), abs(v_forward)))
        else:
            slip_angle = 0.0

        # Declenchement et arret automatique du derapage selon le terrain
        if not self.is_drifting:
            if slip_angle > tile.drift_threshold and total_speed > 1.0:
                self.is_drifting = True
        else:
            if slip_angle < tile.drift_threshold * 0.5 or total_speed < 0.5:
                self.is_drifting = False

        if self.is_drifting:
            # Frottements du sol en derapage (forts sur route, quasi nuls sur glace)
            v_lateral *= (1 - tile.drift_friction * CAR_DRIFT_FRICTION_FACTOR)
            v_forward *= (1 - tile.drift_friction * CAR_DRIFT_SLOWDOWN_FACTOR)
        else:
            # En adherence, la vitesse laterale s'amortit rapidement
            v_lateral *= (1 - CAR_GRIP_FACTOR)

        self.vx = fx * v_forward + lx * v_lateral
        self.vy = fy * v_forward + ly * v_lateral

        self.x += self.vx
        self.y += self.vy
        self.speed = math.hypot(self.vx, self.vy)
        self.update_drift_marks()
    def _darken_color(self, amount: int) -> tuple[int, int, int]:
        """Retourne une version plus foncee de la couleur de la voiture."""
        return tuple(max(0, c - amount) for c in self.color)
        

    def build_sprite(self) -> pygame.Surface:
        """Construit le sprite detaille de la voiture (roues, bande, vitres, phares, aileron)."""
        w = CAR_WIDTH
        h = CAR_HEIGHT
        surf = pygame.Surface((w, h), pygame.SRCALPHA)

        dark_body = self._darken_color(55)
        wheel_color = (25, 25, 30)
        spoiler_color = (35, 35, 45)
        stripe_color = (240, 240, 240)
        headlight_color = (255, 245, 150)
        wheels = [
            (0, 7, 5, 11),
            (w - 5, 7, 5, 11),
            (0, h - 18, 5, 11),
            (w - 5, h - 18, 5, 11),
        ]
        for wheel_rect in wheels:
            pygame.draw.rect(surf, wheel_color, wheel_rect, border_radius=2)
        body_rect = (3, 2, w - 6, h - 4)
        pygame.draw.rect(surf, self.color, body_rect, border_radius=7)
        pygame.draw.rect(surf, dark_body, body_rect, width=2, border_radius=7)
        pygame.draw.rect(surf, stripe_color, (w // 2 - 2, 4, 4, h - 8))
        pygame.draw.rect(surf, (110, 160, 195), (7, 11, w - 14, 6), border_radius=2)
        pygame.draw.rect(surf, dark_body, (7, 17, w - 14, h - 38), border_radius=2)
        pygame.draw.rect(surf, (170, 225, 255), (6, h - 21, w - 12, 9), border_radius=3)
        pygame.draw.rect(surf, headlight_color, (6, h - 6, 5, 3), border_radius=1)
        pygame.draw.rect(surf, headlight_color, (w - 11, h - 6, 5, 3), border_radius=1)
        pygame.draw.rect(surf, spoiler_color, (4, 3, w - 8, 4), border_radius=2)
        return surf

    def _build_effect_sprite(self, is_boosting: bool) -> pygame.Surface:
        """Cree une surface temporaire avec les feux stop et/ou la flamme de boost."""
        margin = 16
        surf = pygame.Surface((CAR_WIDTH, CAR_HEIGHT + 2 * margin), pygame.SRCALPHA)
        surf.blit(self.sprite, (0, margin))

        # Feux stop arriere (en haut de la voiture) avec coeur clair pour ressortir meme sur le rouge
        if self.brake_light_timer > 0:
            left_light = (5, margin + 2, 5, 4)
            right_light = (CAR_WIDTH - 10, margin + 2, 5, 4)
            pygame.draw.rect(surf, (255, 30, 30), left_light, border_radius=1)
            pygame.draw.rect(surf, (255, 30, 30), right_light, border_radius=1)
            pygame.draw.rect(surf, (255, 190, 190), (6, margin + 3, 3, 2))
            pygame.draw.rect(surf, (255, 190, 190), (CAR_WIDTH - 9, margin + 3, 3, 2))

        # Flamme de boost qui scintille legerement derriere l'aileron
        if is_boosting:
            cx = CAR_WIDTH // 2
            base_y = margin + 2
            flame_len = 14 if (pygame.time.get_ticks() // 60) % 2 == 0 else 10

            outer_flame = [
                (cx - 6, base_y),
                (cx + 6, base_y),
                (cx, base_y - flame_len),
            ]
            inner_flame = [
                (cx - 3, base_y),
                (cx + 3, base_y),
                (cx, base_y - flame_len + 4),
            ]
            pygame.draw.polygon(surf, (255, 130, 0), outer_flame)
            pygame.draw.polygon(surf, (255, 240, 120), inner_flame)

        return surf

    def get_rotated_sprite(self) -> tuple[pygame.Surface, pygame.Rect]:
        """Retourne le sprite (avec effets actifs si besoin) tourne selon l'angle."""
        is_boosting = self.boost_timer > 0 or self.speed > CAR_MAX_SPEED + 0.1

        if self.brake_light_timer > 0 or is_boosting:
            base_sprite = self._build_effect_sprite(is_boosting)
        else:
            base_sprite = self.sprite

        rotated = pygame.transform.rotate(base_sprite, -self.angle)
        rect = rotated.get_rect(center=(int(self.x), int(self.y)))
        return rotated, rect
    def resolve_collision(self, other: "Car") -> None:
        """Detecte et resout une collision circulaire avec une autre voiture."""
        dx = other.x - self.x
        dy = other.y - self.y
        distance = math.hypot(dx, dy)
        min_distance = CAR_COLLISION_RADIUS * 2

        if distance >= min_distance:
            return

        # Vecteur normal unitaire reliant les deux voitures
        if distance == 0:
            nx, ny = 1.0, 0.0
        else:
            nx = dx / distance
            ny = dy / distance

        # 1. Repousse les voitures pour supprimer le chevauchement
        overlap = (min_distance - distance) / 2
        self.x -= nx * overlap
        self.y -= ny * overlap
        other.x += nx * overlap
        other.y += ny * overlap

        # 2. Applique un rebond si les voitures se rapprochent
        rel_vx = other.vx - self.vx
        rel_vy = other.vy - self.vy
        vel_along_normal = rel_vx * nx + rel_vy * ny

        if vel_along_normal >= 0:
            return

        impulse = -(1 + CAR_BOUNCE) * vel_along_normal / 2
        self.vx -= impulse * nx
        self.vy -= impulse * ny
        other.vx += impulse * nx
        other.vy += impulse * ny

        self.speed = math.hypot(self.vx, self.vy)
        other.speed = math.hypot(other.vx, other.vy)