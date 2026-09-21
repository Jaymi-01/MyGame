"""
Fluid enemies for Hollow Knight & Silksong:
Wandering Husk, Flying Vengefly, and Great Husk Guard Boss.
Now features instant death when falling or knocked into hazard spikes!
"""

import math
import random
import pygame
from src.settings import GRAVITY, TILE_SIZE
from src.graphics import create_husk_sprite, create_vengefly_sprite, create_boss_sprite

class EnemyBase:
    def __init__(self, x: float, y: float, hp: int, width: int, height: int):
        self.x = float(x)
        self.y = float(y)
        self.hp = hp
        self.max_hp = hp
        self.width = width
        self.height = height
        self.rect = pygame.Rect(int(x), int(y), width, height)
        self.vx = 0.0
        self.vy = 0.0
        self.direction = 1
        self.hit_flash_timer = 0
        self.dead = False
        self.anim_frame = 0.0

    def take_damage(self, damage: int, knockback_dir: int = 0) -> bool:
        self.hp -= damage
        self.hit_flash_timer = 6
        if knockback_dir != 0:
            self.vx = knockback_dir * 5.2
            self.vy = -3.5
        if self.hp <= 0:
            self.dead = True
            return True
        return False

    def check_spike_death(self, hazard_spikes: list, sound_mgr=None, particle_mgr=None) -> bool:
        """Kills the enemy immediately if it falls or gets knocked into hazard spikes."""
        if self.dead:
            return False
        for hit_rect, _ in hazard_spikes:
            if self.rect.colliderect(hit_rect):
                self.take_damage(999)
                if sound_mgr:
                    sound_mgr.play('nail_hit')
                if particle_mgr:
                    particle_mgr.spawn_enemy_defeat(self.rect.centerx, self.rect.centery)
                return True
        return False

class WanderingHusk(EnemyBase):
    def __init__(self, x: float, y: float):
        super().__init__(x, y, hp=3, width=32, height=38)
        self.speed_patrol = 1.3
        self.speed_charge = 3.2
        self.charging = False

    def update(self, tiles: list[pygame.Rect], hazard_spikes: list, player_rect: pygame.Rect,
               sound_mgr=None, particle_mgr=None):
        if self.dead:
            return

        # Check instant death from spikes
        if self.check_spike_death(hazard_spikes, sound_mgr, particle_mgr):
            return

        if self.hit_flash_timer > 0:
            self.hit_flash_timer -= 1

        self.anim_frame += 0.25 if not self.charging else 0.45

        dist_x = player_rect.centerx - self.rect.centerx
        dist_y = abs(player_rect.centery - self.rect.centery)
        if dist_y < 70 and abs(dist_x) < 220:
            self.charging = True
            self.direction = 1 if dist_x > 0 else -1
            if particle_mgr and int(self.anim_frame) % 8 == 0:
                particle_mgr.spawn_run_dust(self.rect.centerx, self.rect.bottom, self.direction)
        else:
            self.charging = False

        target_vx = self.direction * (self.speed_charge if self.charging else self.speed_patrol)
        self.vx += (target_vx - self.vx) * 0.18

        self.vy = min(self.vy + GRAVITY, 11.5)

        self.x += self.vx
        self.rect.x = int(self.x)
        for tile in tiles:
            if self.rect.colliderect(tile):
                if self.vx > 0:
                    self.rect.right = tile.left
                    self.direction = -1
                elif self.vx < 0:
                    self.rect.left = tile.right
                    self.direction = 1
                self.x = float(self.rect.x)

        self.y += self.vy
        self.rect.y = int(self.y)
        on_ground = False
        for tile in tiles:
            if self.rect.colliderect(tile):
                if self.vy > 0:
                    self.rect.bottom = tile.top
                    self.y = float(self.rect.y)
                    self.vy = 0
                    on_ground = True
                elif self.vy < 0:
                    self.rect.top = tile.bottom
                    self.y = float(self.rect.y)
                    self.vy = 0

        # Ledge turn-around
        if on_ground and not self.charging:
            ahead_x = self.rect.right + 2 if self.direction > 0 else self.rect.left - 4
            sensor = pygame.Rect(ahead_x, self.rect.bottom + 2, 4, 8)
            if not any(sensor.colliderect(t) for t in tiles):
                self.direction *= -1

    def draw(self, surface: pygame.Surface, camera_offset: tuple[float, float]):
        if self.dead:
            return
        sprite = create_husk_sprite(int(self.anim_frame), hit_flash=(self.hit_flash_timer > 0))
        if self.direction < 0:
            sprite = pygame.transform.flip(sprite, True, False)
        draw_x = int(self.rect.centerx - camera_offset[0] - sprite.get_width() // 2)
        draw_y = int(self.rect.bottom - camera_offset[1] - sprite.get_height())
        surface.blit(sprite, (draw_x, draw_y))

class Vengefly(EnemyBase):
    def __init__(self, x: float, y: float):
        super().__init__(x, y, hp=2, width=30, height=28)
        self.base_y = float(y)
        self.aggro = False
        self.swoop_timer = 0.0

    def update(self, tiles: list[pygame.Rect], hazard_spikes: list, player_rect: pygame.Rect,
               sound_mgr=None, particle_mgr=None):
        if self.dead:
            return

        # Check instant death from spikes
        if self.check_spike_death(hazard_spikes, sound_mgr, particle_mgr):
            return

        if self.hit_flash_timer > 0:
            self.hit_flash_timer -= 1

        self.anim_frame += 0.35
        self.swoop_timer += 0.05

        dist = math.hypot(player_rect.centerx - self.rect.centerx, player_rect.centery - self.rect.centery)
        if dist < 260:
            self.aggro = True

        if self.aggro:
            dx = player_rect.centerx - self.rect.centerx
            dy = (player_rect.centery - 12) - self.rect.centery
            angle = math.atan2(dy, dx)
            target_vx = math.cos(angle) * 3.4
            target_vy = math.sin(angle) * 3.4 + math.sin(self.swoop_timer * 3.0) * 1.2
            self.vx += (target_vx - self.vx) * 0.12
            self.vy += (target_vy - self.vy) * 0.12
            self.direction = 1 if dx > 0 else -1
        else:
            self.vx *= 0.82
            self.y = self.base_y + math.sin(self.swoop_timer * 2.0) * 14

        self.x += self.vx
        self.y += self.vy
        self.rect.x = int(self.x)
        self.rect.y = int(self.y)

    def draw(self, surface: pygame.Surface, camera_offset: tuple[float, float]):
        if self.dead:
            return
        sprite = create_vengefly_sprite(int(self.anim_frame), hit_flash=(self.hit_flash_timer > 0))
        if self.direction < 0:
            sprite = pygame.transform.flip(sprite, True, False)
        draw_x = int(self.rect.centerx - camera_offset[0] - sprite.get_width() // 2)
        draw_y = int(self.rect.centery - camera_offset[1] - sprite.get_height() // 2)
        surface.blit(sprite, (draw_x, draw_y))

class GreatHuskBoss(EnemyBase):
    def __init__(self, x: float, y: float):
        super().__init__(x, y, hp=16, width=68, height=76)
        self.state = 'idle'
        self.state_timer = 50

    def update(self, tiles: list[pygame.Rect], hazard_spikes: list, player_rect: pygame.Rect,
               sound_mgr=None, camera=None, particle_mgr=None):
        if self.dead:
            return

        # Check death from spikes (boss takes 4 heavy damage if shoved into spikes!)
        for hit_rect, _ in hazard_spikes:
            if self.rect.colliderect(hit_rect):
                self.take_damage(4)
                self.vy = -7.0
                if sound_mgr:
                    sound_mgr.play('nail_hit')
                if particle_mgr:
                    particle_mgr.spawn_pogo_spark(self.rect.centerx, self.rect.bottom)
                break

        if self.hit_flash_timer > 0:
            self.hit_flash_timer -= 1

        self.anim_frame += 0.2
        self.state_timer -= 1

        if self.state in ('idle', 'windup'):
            self.direction = 1 if player_rect.centerx > self.rect.centerx else -1

        if self.state == 'idle':
            self.vx *= 0.72
            if self.state_timer <= 0:
                dist = abs(player_rect.centerx - self.rect.centerx)
                if dist < 200 and random.random() < 0.65:
                    self.state = 'windup'
                    self.state_timer = 35
                else:
                    self.state = 'leap'
                    self.state_timer = 55
                    self.vy = -12.0
                    self.vx = self.direction * 6.0
                    if sound_mgr:
                        sound_mgr.play('jump')

        elif self.state == 'windup':
            self.vx *= 0.4
            if particle_mgr and self.state_timer % 4 == 0:
                club_x = self.rect.right + 10 if self.direction > 0 else self.rect.left - 10
                particle_mgr.spawn_nail_spark(club_x, self.rect.top - 10, self.direction)

            if self.state_timer <= 0:
                self.state = 'slam'
                self.state_timer = 24
                if sound_mgr:
                    sound_mgr.play('boss_slam')
                if camera:
                    camera.shake(12.0)
                if particle_mgr:
                    slam_x = self.rect.right + 20 if self.direction > 0 else self.rect.left - 20
                    particle_mgr.spawn_pogo_spark(slam_x, self.rect.bottom)
                    particle_mgr.spawn_land_dust(slam_x, self.rect.bottom)

        elif self.state == 'slam':
            self.vx *= 0.4
            if self.state_timer <= 0:
                self.state = 'idle'
                self.state_timer = 40

        elif self.state == 'leap':
            if self.state_timer <= 0:
                self.state = 'idle'
                self.state_timer = 35

        self.vy = min(self.vy + GRAVITY, 13.5)

        self.x += self.vx
        self.rect.x = int(self.x)
        for tile in tiles:
            if self.rect.colliderect(tile):
                if self.vx > 0:
                    self.rect.right = tile.left
                elif self.vx < 0:
                    self.rect.left = tile.right
                self.x = float(self.rect.x)

        self.y += self.vy
        self.rect.y = int(self.y)
        for tile in tiles:
            if self.rect.colliderect(tile):
                if self.vy > 0:
                    if self.vy > 8.0 and camera:
                        camera.shake(6.0)
                        if particle_mgr:
                            particle_mgr.spawn_land_dust(self.rect.centerx, self.rect.bottom)
                    self.rect.bottom = tile.top
                    self.y = float(self.rect.y)
                    self.vy = 0
                elif self.vy < 0:
                    self.rect.top = tile.bottom
                    self.y = float(self.rect.y)
                    self.vy = 0

    def draw(self, surface: pygame.Surface, camera_offset: tuple[float, float]):
        if self.dead:
            return
        is_attacking = (self.state in ('windup', 'slam'))
        sprite = create_boss_sprite(int(self.anim_frame), attacking=is_attacking, hit_flash=(self.hit_flash_timer > 0))
        if self.direction < 0:
            sprite = pygame.transform.flip(sprite, True, False)
        draw_x = int(self.rect.centerx - camera_offset[0] - sprite.get_width() // 2)
        draw_y = int(self.rect.bottom - camera_offset[1] - sprite.get_height())
        surface.blit(sprite, (draw_x, draw_y))
