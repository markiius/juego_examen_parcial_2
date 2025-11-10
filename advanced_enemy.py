import pygame
import math
from enemy import Enemy
from weapons import Bullet
import constantes as ks

class AdvancedEnemy(Enemy):
    def __init__(self, x, y, patrol_x_range=None, patrol_y_range=None):
        super().__init__(x, y, patrol_x_range, patrol_y_range,
                         mode_interval=3000,
                         speed_x=4,
                         speed_y=3,
                         sprite_path="assets/sprites/Knight_Walk.png")

        # Weapon properties
        self.weapon_cooldown = 2000  # 2 seconds between shots
        self.last_shot_time = pygame.time.get_ticks()
        self.bullets = []

    def shoot_at_player(self, player):
        current_time = pygame.time.get_ticks()
        if current_time - self.last_shot_time > self.weapon_cooldown:
            # Calculate angle to player
            dx = player.rect.centerx - self.rect.centerx
            dy = player.rect.centery - self.rect.centery
            angle = math.degrees(math.atan2(dy, dx))

            # Create bullet
            bullet = Bullet(
                self.rect.centerx,
                self.rect.centery,
                angle,
                velocidad=10
            )
            self.bullets.append(bullet)
            self.last_shot_time = current_time

    def update(self, player, collision_rects=None, shooting_allowed=False, frozen=False):
        """
        Actualiza movimiento/animación y (si corresponde) dispara hacia el jugador.
        - shooting_allowed: si True permite disparar.
        - frozen: si True no se mueve ni actualizan las balas.
        """
        if not frozen:
            super().actualizar(collision_rects)
            if shooting_allowed:
                self.shoot_at_player(player)

        # Update bullets only if not frozen
        if not frozen:
            for bullet in self.bullets[:]:
                bullet.update()
                if (bullet.rect.right < 0 or bullet.rect.left > ks.WIDTH_WINDOW or
                        bullet.rect.bottom < 0 or bullet.rect.top > ks.HIGH_WINDOW):
                    try:
                        self.bullets.remove(bullet)
                    except ValueError:
                        pass

    def dibujar(self, superficie, player=None, collision_rects=None, shooting_allowed=False, frozen=False):
        # Dibuja el enemigo (posiblemente sin actualizar si frozen=True)
        super().dibujar(superficie, collision_rects, frozen=frozen)
        if player:
            # actualizar (movimiento + disparo) y dibujar balas
            self.update(player, collision_rects, shooting_allowed=shooting_allowed, frozen=frozen)
            for bullet in self.bullets:
                bullet.dibujar(superficie)