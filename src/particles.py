"""
Advanced particle simulation for Hollow Knight:
Needle slash sparks, chitin shell shards, soul absorption wisps,
healing spiral orbits, dash wake streaks, and boss debris chunks.
"""

import math
import random
import pygame

class Particle:
    def __init__(self, x: float, y: float, vx: float, vy: float, color: tuple, size: float,
                 lifetime: int, gravity: float = 0.0, drag: float = 0.98, shrink: bool = True):
        self.x = x
        self.y = y
        self.vx = vx
        self.vy = vy
        self.color = color
        self.size = size
        self.max_lifetime = lifetime
        self.lifetime = lifetime
        self.gravity = gravity
        self.drag = drag
        self.shrink = shrink

    def update(self) -> bool:
        self.x += self.vx
        self.y += self.vy
        self.vx *= self.drag
        self.vy = (self.vy + self.gravity) * self.drag
        self.lifetime -= 1
        return self.lifetime > 0

    def draw(self, surface: pygame.Surface, camera_offset: tuple[float, float]):
        screen_x = int(self.x - camera_offset[0])
        screen_y = int(self.y - camera_offset[1])
        progress = self.lifetime / self.max_lifetime
        current_size = max(1.0, self.size * progress if self.shrink else self.size)

        if len(self.color) == 4:
            alpha = int(self.color[3] * progress)
            surf = pygame.Surface((int(current_size * 2 + 2), int(current_size * 2 + 2)), pygame.SRCALPHA)
            c = (self.color[0], self.color[1], self.color[2], alpha)
            pygame.draw.circle(surf, c, (int(current_size + 1), int(current_size + 1)), int(current_size))
            surface.blit(surf, (screen_x - int(current_size + 1), screen_y - int(current_size + 1)))
        else:
            pygame.draw.circle(surface, self.color, (screen_x, screen_y), int(current_size))

class SoulWispParticle:
    """Soul essence that curves gracefully toward the Knight to fill the SOUL vessel."""
    def __init__(self, x: float, y: float, target_x: float, target_y: float):
        self.x = x
        self.y = y
        self.target_x = target_x
        self.target_y = target_y
        angle = random.uniform(0, 6.28)
        initial_speed = random.uniform(3.0, 7.0)
        self.vx = math.cos(angle) * initial_speed
        self.vy = math.sin(angle) * initial_speed
        self.lifetime = random.randint(22, 34)
        self.max_lifetime = self.lifetime
        self.color = random.choice([(120, 240, 255), (255, 255, 255), (60, 200, 255)])

    def update_target(self, tx: float, ty: float):
        self.target_x = tx
        self.target_y = ty

    def update(self) -> bool:
        # Accelerate smoothly toward target
        dx = self.target_x - self.x
        dy = self.target_y - self.y
        dist = max(1.0, math.hypot(dx, dy))
        # Homing steering force
        steer_accel = 0.95
        self.vx += (dx / dist) * steer_accel
        self.vy += (dy / dist) * steer_accel
        # Cap speed
        speed = math.hypot(self.vx, self.vy)
        if speed > 11.0:
            self.vx = (self.vx / speed) * 11.0
            self.vy = (self.vy / speed) * 11.0

        self.x += self.vx
        self.y += self.vy
        self.lifetime -= 1
        return self.lifetime > 0 and dist > 8.0

    def draw(self, surface: pygame.Surface, camera_offset: tuple[float, float]):
        screen_x = int(self.x - camera_offset[0])
        screen_y = int(self.y - camera_offset[1])
        alpha = int(240 * (self.lifetime / self.max_lifetime))
        surf = pygame.Surface((12, 12), pygame.SRCALPHA)
        pygame.draw.circle(surf, (*self.color, alpha), (6, 6), 4)
        pygame.draw.circle(surf, (255, 255, 255, alpha), (6, 6), 2)
        surface.blit(surf, (screen_x - 6, screen_y - 6))

class ParticleManager:
    def __init__(self):
        self.particles: list[Particle] = []
        self.soul_wisps: list[SoulWispParticle] = []

    def update(self, player_center: tuple[float, float] = None):
        self.particles = [p for p in self.particles if p.update()]
        if player_center:
            for w in self.soul_wisps:
                w.update_target(player_center[0], player_center[1])
        self.soul_wisps = [w for w in self.soul_wisps if w.update()]

    def draw(self, surface: pygame.Surface, camera_offset: tuple[float, float]):
        for p in self.particles:
            p.draw(surface, camera_offset)
        for w in self.soul_wisps:
            w.draw(surface, camera_offset)

    def spawn_nail_spark(self, x: float, y: float, direction: int = 1):
        """Needle slash sparks and chitin shards sprayed at slice angle."""
        base_angle = 0.0 if direction > 0 else math.pi
        for _ in range(16):
            angle = base_angle + random.uniform(-0.9, 0.9)
            speed = random.uniform(4.0, 9.5)
            vx = math.cos(angle) * speed
            vy = math.sin(angle) * speed - 1.8
            color = random.choice([(255, 255, 255), (100, 235, 255), (220, 250, 255)])
            self.particles.append(Particle(x, y, vx, vy, color, random.uniform(2.5, 4.5),
                                           random.randint(10, 18), gravity=0.25, drag=0.96))

        # Chitin dark shell shards
        for _ in range(6):
            angle = random.uniform(0, 6.28)
            speed = random.uniform(2.0, 5.0)
            self.particles.append(Particle(x, y, math.cos(angle) * speed, math.sin(angle) * speed,
                                           (38, 32, 45), random.uniform(3.0, 5.0),
                                           random.randint(15, 25), gravity=0.35, drag=0.97))

    def spawn_pogo_spark(self, x: float, y: float):
        """Downward high-energy metallic spray upon pogo impact."""
        for _ in range(22):
            angle = random.uniform(0.15, math.pi - 0.15)
            speed = random.uniform(5.0, 10.5)
            vx = math.cos(angle) * speed
            vy = math.sin(angle) * speed
            color = random.choice([(255, 255, 255), (80, 225, 255), (255, 230, 120)])
            self.particles.append(Particle(x, y, vx, vy, color, random.uniform(2.5, 5.5),
                                           random.randint(12, 22), gravity=0.3, drag=0.97))

    def spawn_soul_absorb(self, start_x: float, start_y: float, target_x: float, target_y: float):
        """Spawns homing soul essence wisps that fly toward the player."""
        for _ in range(7):
            self.soul_wisps.append(SoulWispParticle(start_x, start_y, target_x, target_y))

    def spawn_focus_charge(self, x: float, y: float):
        """Inward spiraling luminous soul motes while focusing."""
        for _ in range(4):
            angle = random.uniform(0, 6.28)
            dist = random.uniform(28, 52)
            px = x + math.cos(angle) * dist
            py = y + math.sin(angle) * dist
            # Spiral inward
            vx = -math.cos(angle) * 2.5 - math.sin(angle) * 1.5
            vy = -math.sin(angle) * 2.5 + math.cos(angle) * 1.5
            color = (130, 240, 255, 220)
            self.particles.append(Particle(px, py, vx, vy, color, random.uniform(2.5, 4.5),
                                           random.randint(14, 20), drag=0.98))

    def spawn_dash_cloud(self, x: float, y: float, direction: int):
        """Air wake and cloak streaks during dash."""
        for _ in range(12):
            vx = -direction * random.uniform(2.0, 5.5)
            vy = random.uniform(-1.8, 1.8)
            color = random.choice([(80, 105, 130, 180), (120, 220, 255, 160), (240, 250, 255, 180)])
            self.particles.append(Particle(x, y, vx, vy, color, random.uniform(3.0, 6.5),
                                           random.randint(12, 22), drag=0.95))

    def spawn_run_dust(self, x: float, y: float, direction: int):
        for _ in range(2):
            vx = -direction * random.uniform(0.6, 2.0)
            vy = random.uniform(-1.2, -0.2)
            color = random.choice([(65, 75, 90), (90, 105, 120)])
            self.particles.append(Particle(x, y, vx, vy, color, random.uniform(2.0, 3.8),
                                           random.randint(12, 18), gravity=0.1))

    def spawn_jump_dust(self, x: float, y: float):
        for _ in range(8):
            vx = random.uniform(-2.8, 2.8)
            vy = random.uniform(0.5, 2.2)
            color = (85, 100, 115)
            self.particles.append(Particle(x, y, vx, vy, color, random.uniform(2.5, 4.5),
                                           random.randint(14, 22), gravity=0.15))

    def spawn_land_dust(self, x: float, y: float):
        for _ in range(12):
            vx = random.uniform(-4.0, 4.0)
            vy = random.uniform(-1.8, -0.2)
            color = random.choice([(85, 100, 120), (110, 125, 145)])
            self.particles.append(Particle(x, y, vx, vy, color, random.uniform(3.0, 5.5),
                                           random.randint(14, 24), gravity=0.15))

    def spawn_wall_dust(self, x: float, y: float, facing_right: bool):
        vx = random.uniform(0.6, 1.8) if facing_right else random.uniform(-1.8, -0.6)
        vy = random.uniform(-1.2, 0.4)
        self.particles.append(Particle(x, y, vx, vy, (95, 110, 130), random.uniform(2.0, 3.8), 12))

    def spawn_enemy_defeat(self, x: float, y: float):
        """Massive soul and void explosion upon defeating an enemy."""
        for _ in range(28):
            angle = random.uniform(0, 6.28)
            speed = random.uniform(2.5, 7.5)
            vx = math.cos(angle) * speed
            vy = math.sin(angle) * speed - 1.0
            color = random.choice([(18, 20, 30), (45, 55, 75), (100, 225, 255), (255, 255, 255)])
            self.particles.append(Particle(x, y, vx, vy, color, random.uniform(3.5, 7.0),
                                           random.randint(24, 40), gravity=0.2, drag=0.96))

    def spawn_portal_ring(self, x: float, y: float):
        if random.random() < 0.35:
            angle = random.uniform(0, 6.28)
            dist = random.uniform(16, 32)
            px = x + math.cos(angle) * dist
            py = y + math.sin(angle) * dist
            vx = -math.cos(angle) * 0.9
            vy = -math.sin(angle) * 0.9
            color = random.choice([(64, 224, 208), (100, 230, 255), (240, 250, 255)])
            self.particles.append(Particle(px, py, vx, vy, color, random.uniform(2.0, 4.0), 26))
