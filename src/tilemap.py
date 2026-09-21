"""
Level tilemap parsing with benches, water pools, moving platforms, and dense architecture.
"""

import math
import random
import pygame
from src.settings import (
    TILE_SIZE,
    WINDOW_WIDTH,
    WINDOW_HEIGHT,
    COLOR_BG_DEEP,
    COLOR_BG_CYAN,
    COLOR_MIST
)
from src.graphics import (
    create_gradient_surface,
    create_tile_hallownest,
    create_tile_moving_platform,
    create_spikes,
    create_coin_frames,
    create_portal_frame,
    create_bench_surface,
    create_water_surface
)
from src.enemy import WanderingHusk, Vengefly, GreatHuskBoss

class Bench:
    def __init__(self, x: float, y: float):
        self.x = float(x)
        self.y = float(y) + 4
        self.width = 68
        self.height = 36
        self.rect = pygame.Rect(int(self.x), int(self.y), self.width, self.height)
        self.sprite = create_bench_surface(self.width, self.height)

    def draw(self, surface: pygame.Surface, camera_offset: tuple[float, float]):
        draw_x = int(self.rect.x - camera_offset[0])
        draw_y = int(self.rect.y - camera_offset[1])
        surface.blit(self.sprite, (draw_x, draw_y))

class MovingPlatform:
    def __init__(self, x: float, y: float, axis: str = 'h', distance: float = 160, speed: float = 1.6):
        self.start_x = float(x)
        self.start_y = float(y)
        self.axis = axis
        self.distance = distance
        self.speed = speed
        self.width = TILE_SIZE * 2
        self.height = 14
        self.rect = pygame.Rect(int(self.start_x), int(self.start_y), self.width, self.height)
        self.sprite = create_tile_moving_platform(self.width, self.height)
        self.progress = 0.0
        self.dx = 0.0
        self.dy = 0.0

    def update(self):
        old_x = self.rect.x
        old_y = self.rect.y
        self.progress += 0.02 * self.speed
        offset = (math.sin(self.progress) * 0.5 + 0.5) * self.distance
        if self.axis == 'h':
            self.rect.x = int(self.start_x + offset)
        else:
            self.rect.y = int(self.start_y + offset)
        self.dx = float(self.rect.x - old_x)
        self.dy = float(self.rect.y - old_y)

    def draw(self, surface: pygame.Surface, camera_offset: tuple[float, float]):
        draw_x = int(self.rect.x - camera_offset[0])
        draw_y = int(self.rect.y - camera_offset[1])
        surface.blit(self.sprite, (draw_x, draw_y))

class GeoCoin:
    def __init__(self, x: float, y: float):
        self.x = float(x)
        self.y = float(y)
        self.base_y = float(y)
        self.rect = pygame.Rect(int(self.x) + 8, int(self.y) + 8, 24, 24)
        self.anim_frame = random.uniform(0, 8)
        self.collected = False

    def update(self):
        self.anim_frame += 0.2
        self.y = self.base_y + math.sin(self.anim_frame * 0.5) * 4
        self.rect.y = int(self.y) + 8

    def draw(self, surface: pygame.Surface, coin_frames: list[pygame.Surface], camera_offset: tuple[float, float]):
        if self.collected:
            return
        frame_idx = int(self.anim_frame) % len(coin_frames)
        sprite = coin_frames[frame_idx]
        draw_x = int(self.x + TILE_SIZE // 2 - sprite.get_width() // 2 - camera_offset[0])
        draw_y = int(self.y + TILE_SIZE // 2 - sprite.get_height() // 2 - camera_offset[1])
        surface.blit(sprite, (draw_x, draw_y))

class AncientArchway:
    def __init__(self, x: float, y: float):
        self.x = float(x)
        self.y = float(y)
        self.width = 44
        self.height = 54
        self.rect = pygame.Rect(int(self.x) - 4, int(self.y) - 8, self.width, self.height)
        self.angle = 0.0

    def update(self):
        self.angle += 0.06

    def draw(self, surface: pygame.Surface, camera_offset: tuple[float, float]):
        sprite = create_portal_frame(self.angle, 58)
        draw_x = int(self.rect.centerx - sprite.get_width() // 2 - camera_offset[0])
        draw_y = int(self.rect.centery - sprite.get_height() // 2 - camera_offset[1])
        surface.blit(sprite, (draw_x, draw_y))

class Camera:
    def __init__(self, level_width: int, level_height: int):
        self.level_width = level_width
        self.level_height = level_height
        self.offset_x = 0.0
        self.offset_y = 0.0
        self.shake_intensity = 0.0

    def shake(self, intensity: float = 6.0):
        self.shake_intensity = max(self.shake_intensity, intensity)

    def update(self, target_rect: pygame.Rect):
        desired_x = target_rect.centerx - WINDOW_WIDTH // 2
        desired_y = target_rect.centery - WINDOW_HEIGHT // 2

        self.offset_x += (desired_x - self.offset_x) * 0.1
        self.offset_y += (desired_y - self.offset_y) * 0.1

        max_x = max(0, self.level_width - WINDOW_WIDTH)
        max_y = max(0, self.level_height - WINDOW_HEIGHT)
        self.offset_x = max(0.0, min(float(max_x), self.offset_x))
        self.offset_y = max(0.0, min(float(max_y), self.offset_y))

        if self.shake_intensity > 0.2:
            self.shake_intensity *= 0.85
        else:
            self.shake_intensity = 0.0

    def get_offset(self) -> tuple[float, float]:
        if self.shake_intensity > 0:
            sx = random.uniform(-self.shake_intensity, self.shake_intensity)
            sy = random.uniform(-self.shake_intensity, self.shake_intensity)
            return (self.offset_x + sx, self.offset_y + sy)
        return (self.offset_x, self.offset_y)

class AtmosphericBackground:
    def __init__(self):
        self.gradient = create_gradient_surface(WINDOW_WIDTH, WINDOW_HEIGHT, COLOR_BG_DEEP, COLOR_BG_CYAN)
        self.spores = [
            {'x': random.randint(0, WINDOW_WIDTH), 'y': random.randint(0, WINDOW_HEIGHT),
             'speed_x': random.uniform(-0.4, 0.4), 'speed_y': random.uniform(-0.7, -0.2),
             'radius': random.uniform(1.8, 3.8), 'pulse': random.uniform(0, 6.28)}
            for _ in range(45)
        ]
        self.stalactites = [
            {'x': i * 140 + random.randint(-20, 20), 'w': random.randint(30, 60), 'h': random.randint(80, 180)}
            for i in range(12)
        ]

    def update(self):
        for s in self.spores:
            s['x'] += s['speed_x']
            s['y'] += s['speed_y']
            s['pulse'] += 0.06
            if s['y'] < -10:
                s['y'] = WINDOW_HEIGHT + 10
                s['x'] = random.randint(0, WINDOW_WIDTH)

    def draw(self, surface: pygame.Surface, camera_offset: tuple[float, float]):
        surface.blit(self.gradient, (0, 0))

        pillar_w = 46
        shift = -camera_offset[0] * 0.15
        for i in range(-1, int(WINDOW_WIDTH // 200) + 3):
            px = i * 200 + (shift % 200)
            pygame.draw.rect(surface, (20, 26, 38), (px, 0, pillar_w, WINDOW_HEIGHT))
            pygame.draw.rect(surface, (15, 20, 30), (px, 0, pillar_w, WINDOW_HEIGHT), 1)
            pygame.draw.ellipse(surface, (15, 20, 30), (px + 6, 40, pillar_w - 12, 60))

        stal_shift = -camera_offset[0] * 0.08
        for st in self.stalactites:
            sx = (st['x'] + stal_shift) % (WINDOW_WIDTH + 100) - 50
            pts = [(sx, 0), (sx + st['w'], 0), (sx + st['w'] // 2, st['h'])]
            pygame.draw.polygon(surface, (16, 22, 34), pts)

        for s in self.spores:
            sx = (s['x'] - camera_offset[0] * 0.05) % WINDOW_WIDTH
            sy = (s['y'] - camera_offset[1] * 0.05) % WINDOW_HEIGHT
            alpha = int(150 + 90 * math.sin(s['pulse']))
            spore_surf = pygame.Surface((14, 14), pygame.SRCALPHA)
            pygame.draw.circle(spore_surf, (80, 220, 255, alpha // 2), (7, 7), int(s['radius'] + 2))
            pygame.draw.circle(spore_surf, (160, 245, 255, alpha), (7, 7), int(s['radius']))
            surface.blit(spore_surf, (sx - 7, sy - 7))

class Level:
    def __init__(self, raw_layout: list[str]):
        self.raw_layout = raw_layout
        self.height_tiles = len(raw_layout)
        self.width_tiles = max(len(row) for row in raw_layout)
        self.pixel_width = self.width_tiles * TILE_SIZE
        self.pixel_height = self.height_tiles * TILE_SIZE

        self.tile_stone = create_tile_hallownest(TILE_SIZE)
        self.spike_up = create_spikes('up', TILE_SIZE)
        self.spike_down = create_spikes('down', TILE_SIZE)
        self.spike_left = create_spikes('left', TILE_SIZE)
        self.spike_right = create_spikes('right', TILE_SIZE)
        self.coin_frames = create_coin_frames(11)

        self.solid_rects: list[pygame.Rect] = []
        self.tile_data: list[tuple[pygame.Rect, pygame.Surface]] = []
        self.water_rects: list[pygame.Rect] = []
        self.hazard_spikes: list[tuple[pygame.Rect, pygame.Surface]] = []
        self.moving_platforms: list[MovingPlatform] = []
        self.benches: list[Bench] = []
        self.coins: list[GeoCoin] = []
        self.enemies: list = []
        self.boss: GreatHuskBoss = None
        self.portal: AncientArchway = None
        self.player_spawn = (100, 100)
        self.anim_tick = 0

        self._parse()

    def _parse(self):
        for row_idx, row in enumerate(self.raw_layout):
            for col_idx, char in enumerate(row):
                x = col_idx * TILE_SIZE
                y = row_idx * TILE_SIZE
                rect = pygame.Rect(x, y, TILE_SIZE, TILE_SIZE)

                if char == '#':
                    self.solid_rects.append(rect)
                    self.tile_data.append((rect, self.tile_stone))
                elif char == '~':
                    self.water_rects.append(rect)
                elif char == 'S':
                    self.benches.append(Bench(x, y))
                elif char == '^':
                    hit_rect = pygame.Rect(x + 4, y + 14, TILE_SIZE - 8, TILE_SIZE - 14)
                    self.hazard_spikes.append((hit_rect, self.spike_up))
                elif char == 'v':
                    hit_rect = pygame.Rect(x + 4, y, TILE_SIZE - 8, TILE_SIZE - 14)
                    self.hazard_spikes.append((hit_rect, self.spike_down))
                elif char == '<':
                    hit_rect = pygame.Rect(x, y + 4, TILE_SIZE - 14, TILE_SIZE - 8)
                    self.hazard_spikes.append((hit_rect, self.spike_left))
                elif char == '>':
                    hit_rect = pygame.Rect(x + 14, y + 4, TILE_SIZE - 14, TILE_SIZE - 8)
                    self.hazard_spikes.append((hit_rect, self.spike_right))
                elif char == 'M':
                    self.moving_platforms.append(MovingPlatform(x, y, axis='h', distance=120))
                elif char == 'C':
                    self.coins.append(GeoCoin(x, y))
                elif char == 'H':
                    self.enemies.append(WanderingHusk(x, y))
                elif char == 'F':
                    self.enemies.append(Vengefly(x, y))
                elif char == 'B':
                    self.boss = GreatHuskBoss(x, y)
                    self.enemies.append(self.boss)
                elif char == 'G':
                    self.portal = AncientArchway(x, y)
                elif char == 'P':
                    self.player_spawn = (x, y)

    def update(self, player_rect: pygame.Rect, sound_mgr=None, camera=None, particle_mgr=None):
        self.anim_tick += 1
        for mp in self.moving_platforms:
            mp.update()
        for coin in self.coins:
            coin.update()
        for enemy in self.enemies:
            if isinstance(enemy, GreatHuskBoss):
                enemy.update(self.solid_rects, self.hazard_spikes, player_rect, sound_mgr, camera, particle_mgr)
            elif isinstance(enemy, WanderingHusk):
                enemy.update(self.solid_rects, self.hazard_spikes, player_rect, sound_mgr, particle_mgr)
            else:
                enemy.update(self.solid_rects, self.hazard_spikes, player_rect, sound_mgr, particle_mgr)
        if self.portal:
            self.portal.update()

    def draw(self, surface: pygame.Surface, camera_offset: tuple[float, float]):
        cam_x, cam_y = camera_offset
        view_rect = pygame.Rect(cam_x - TILE_SIZE, cam_y - TILE_SIZE, WINDOW_WIDTH + TILE_SIZE * 2, WINDOW_HEIGHT + TILE_SIZE * 2)

        # Draw solid stone tiles
        for rect, sprite in self.tile_data:
            if view_rect.colliderect(rect):
                surface.blit(sprite, (rect.x - cam_x, rect.y - cam_y))

        # Draw water pools
        for w_rect in self.water_rects:
            if view_rect.colliderect(w_rect):
                water_surf = create_water_surface(TILE_SIZE, self.anim_tick)
                surface.blit(water_surf, (w_rect.x - cam_x, w_rect.y - cam_y))

        # Draw resting benches
        for bench in self.benches:
            if view_rect.colliderect(bench.rect):
                bench.draw(surface, camera_offset)

        # Draw spikes
        for hit_rect, sprite in self.hazard_spikes:
            if view_rect.colliderect(hit_rect):
                draw_x = (hit_rect.x - 4 if sprite != self.spike_right else hit_rect.x - 14) - cam_x
                draw_y = (hit_rect.y - 14 if sprite == self.spike_up else hit_rect.y) - cam_y
                surface.blit(sprite, (draw_x, draw_y))

        # Draw moving platforms
        for mp in self.moving_platforms:
            mp.draw(surface, camera_offset)

        # Draw Geo crystals
        for coin in self.coins:
            if not coin.collected and view_rect.colliderect(coin.rect):
                coin.draw(surface, self.coin_frames, camera_offset)

        # Draw portal
        if self.portal and view_rect.colliderect(self.portal.rect):
            self.portal.draw(surface, camera_offset)

        # Draw enemies
        for enemy in self.enemies:
            if not enemy.dead and view_rect.colliderect(enemy.rect):
                enemy.draw(surface, camera_offset)
