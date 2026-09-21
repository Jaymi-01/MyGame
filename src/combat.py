"""
High-fidelity combat VFX:
Cinematic sweeping nail slash ribbons, expanding impact shockwaves,
Vengeful Spirit soul projectiles, and fading dash afterimages.
"""

import math
import random
import pygame
from src.settings import (
    SLASH_DURATION,
    SLASH_DAMAGE,
    SPELL_SPEED,
    SPELL_DAMAGE,
    COLOR_SLASH,
    COLOR_SLASH_GLOW,
    COLOR_SOUL_CYAN,
    COLOR_SOUL_WHITE
)

class ImpactShockwave:
    """Expanding energetic shockwave ring on heavy impacts and pogo bounces."""
    def __init__(self, x: float, y: float, max_radius: float = 38, color: tuple = (180, 240, 255)):
        self.x = x
        self.y = y
        self.radius = 4.0
        self.max_radius = max_radius
        self.color = color
        self.lifetime = 14
        self.max_lifetime = 14

    def update(self) -> bool:
        self.lifetime -= 1
        progress = 1.0 - (self.lifetime / self.max_lifetime)
        self.radius = 4.0 + (self.max_radius - 4.0) * (progress ** 0.7)
        return self.lifetime > 0

    def draw(self, surface: pygame.Surface, camera_offset: tuple[float, float]):
        alpha = int(220 * (self.lifetime / self.max_lifetime))
        if alpha <= 0:
            return
        draw_x = int(self.x - camera_offset[0])
        draw_y = int(self.y - camera_offset[1])
        r = int(self.radius)

        surf = pygame.Surface((r * 2 + 4, r * 2 + 4), pygame.SRCALPHA)
        c = (self.color[0], self.color[1], self.color[2], alpha)
        pygame.draw.circle(surf, c, (r + 2, r + 2), r, max(1, int(3 * (self.lifetime / self.max_lifetime))))
        surface.blit(surf, (draw_x - r - 2, draw_y - r - 2))

class SlashAttack:
    """
    Cinematic Nail Slash with sweeping crescent energy ribbon.
    Features tapering blade tips, glowing aura, and directional swipe arcs.
    """
    def __init__(self, x: float, y: float, direction: str, facing_right: bool):
        self.direction = direction  # 'forward', 'up', 'down'
        self.facing_right = facing_right
        self.duration = SLASH_DURATION
        self.timer = SLASH_DURATION
        self.damage = SLASH_DAMAGE
        self.hit_entities = set()
        self.hit_spikes = False

        # Hitbox dimensions
        if direction == 'forward':
            w, h = 68, 50
            hx = x + (14 if facing_right else -w - 14)
            hy = y - 8
        elif direction == 'up':
            w, h = 62, 58
            hx = x - w // 2
            hy = y - h + 10
        else:  # 'down' (pogo)
            w, h = 64, 58
            hx = x - w // 2
            hy = y + 22

        self.rect = pygame.Rect(int(hx), int(hy), w, h)
        self.center_x = x
        self.center_y = y

    def update(self) -> bool:
        self.timer -= 1
        return self.timer > 0

    def draw(self, surface: pygame.Surface, camera_offset: tuple[float, float]):
        progress = 1.0 - (self.timer / self.duration)
        alpha = int(255 * math.sin(progress * math.pi))
        if alpha <= 5:
            return

        cam_x, cam_y = camera_offset
        w = self.rect.width + 36
        h = self.rect.height + 36
        slash_surf = pygame.Surface((w, h), pygame.SRCALPHA)
        cx, cy = w // 2, h // 2

        # Generate smooth crescent ribbon points
        outer_points = []
        inner_points = []
        num_pts = 16

        if self.direction == 'forward':
            base_r = 38.0
            sweep_start = -1.2 if self.facing_right else math.pi - 0.3
            sweep_end = 0.5 if self.facing_right else math.pi + 1.4
            
            for i in range(num_pts + 1):
                t = i / num_pts
                ang = sweep_start + (sweep_end - sweep_start) * t
                # Thickness bulges in center, tapers at ends
                thickness = math.sin(t * math.pi) * 16.0
                ro = base_r + thickness * 0.7
                ri = max(6.0, base_r - thickness * 0.7)
                
                ox = cx + math.cos(ang) * ro
                oy = cy + math.sin(ang) * (ro * 0.85)
                ix = cx + math.cos(ang) * ri
                iy = cy + math.sin(ang) * (ri * 0.85)
                outer_points.append((ox, oy))
                inner_points.append((ix, iy))

        elif self.direction == 'up':
            base_r = 36.0
            sweep_start = -math.pi * 0.9
            sweep_end = -math.pi * 0.1
            for i in range(num_pts + 1):
                t = i / num_pts
                ang = sweep_start + (sweep_end - sweep_start) * t
                thickness = math.sin(t * math.pi) * 18.0
                ro = base_r + thickness * 0.6
                ri = max(6.0, base_r - thickness * 0.6)
                ox = cx + math.cos(ang) * ro
                oy = cy + math.sin(ang) * ro
                ix = cx + math.cos(ang) * ri
                iy = cy + math.sin(ang) * ri
                outer_points.append((ox, oy))
                inner_points.append((ix, iy))

        else:  # 'down' (pogo)
            base_r = 36.0
            sweep_start = math.pi * 0.1
            sweep_end = math.pi * 0.9
            for i in range(num_pts + 1):
                t = i / num_pts
                ang = sweep_start + (sweep_end - sweep_start) * t
                thickness = math.sin(t * math.pi) * 18.0
                ro = base_r + thickness * 0.6
                ri = max(6.0, base_r - thickness * 0.6)
                ox = cx + math.cos(ang) * ro
                oy = cy + math.sin(ang) * ro
                ix = cx + math.cos(ang) * ri
                iy = cy + math.sin(ang) * ri
                outer_points.append((ox, oy))
                inner_points.append((ix, iy))

        # Combine into closed polygon ribbon
        polygon_pts = outer_points + list(reversed(inner_points))
        if len(polygon_pts) >= 3:
            # 1. Outer Cyan Energy Glow
            glow_surf = pygame.Surface((w, h), pygame.SRCALPHA)
            pygame.draw.polygon(glow_surf, (*COLOR_SLASH_GLOW, int(alpha * 0.6)), polygon_pts)
            slash_surf.blit(glow_surf, (0, 0))

            # 2. Crisp Blinding White Blade Ribbon
            blade_surf = pygame.Surface((w, h), pygame.SRCALPHA)
            pygame.draw.polygon(blade_surf, (255, 255, 255, alpha), polygon_pts)
            slash_surf.blit(blade_surf, (0, 0))

        draw_x = int(self.rect.centerx - cam_x - w // 2)
        draw_y = int(self.rect.centery - cam_y - h // 2)
        surface.blit(slash_surf, (draw_x, draw_y))

class SpellProjectile:
    """Vengeful Spirit spell with spiraling soul wisps and glowing head."""
    def __init__(self, x: float, y: float, facing_right: bool):
        self.x = float(x)
        self.y = float(y)
        self.facing_right = facing_right
        self.speed = SPELL_SPEED if facing_right else -SPELL_SPEED
        self.width = 58
        self.height = 32
        self.rect = pygame.Rect(int(self.x), int(self.y), self.width, self.height)
        self.lifetime = 44
        self.damage = SPELL_DAMAGE
        self.hit_entities = set()
        self.anim_tick = 0

    def update(self) -> bool:
        self.x += self.speed
        self.rect.x = int(self.x)
        self.lifetime -= 1
        self.anim_tick += 1
        return self.lifetime > 0

    def draw(self, surface: pygame.Surface, camera_offset: tuple[float, float]):
        cam_x, cam_y = camera_offset
        draw_x = int(self.rect.x - cam_x)
        draw_y = int(self.rect.y - cam_y)

        surf = pygame.Surface((self.width + 24, self.height + 24), pygame.SRCALPHA)
        cx, cy = (self.width + 24) // 2, (self.height + 24) // 2

        # Outer glowing halo
        pygame.draw.ellipse(surf, (*COLOR_SOUL_CYAN, 80), (4, 4, self.width + 16, self.height + 16))
        # Core spirit skull body
        body_rect = pygame.Rect(8, 8, self.width, self.height)
        pygame.draw.ellipse(surf, COLOR_SOUL_CYAN, body_rect)
        inner_rect = body_rect.inflate(-8, -6)
        pygame.draw.ellipse(surf, COLOR_SOUL_WHITE, inner_rect)

        # Spiraling trailing wisps
        for i in range(4):
            offset_x = (20 + i * 9) if not self.facing_right else -(20 + i * 9)
            wave = math.sin(self.anim_tick * 0.45 + i * 1.2) * (8 + i * 2)
            px = cx + offset_x
            py = cy + wave
            wisp_r = max(2, 8 - i * 2)
            pygame.draw.circle(surf, (*COLOR_SOUL_CYAN, max(40, 180 - i * 38)), (int(px), int(py)), wisp_r)

        surface.blit(surf, (draw_x - 12, draw_y - 12))

class GhostAfterimage:
    """Silky translucent ghost silhouette left behind during a Mothwing Cloak dash."""
    def __init__(self, surface: pygame.Surface, x: int, y: int):
        self.surf = surface.copy()
        # Cyan-shifted tint
        tint = pygame.Surface(self.surf.get_size(), pygame.SRCALPHA)
        tint.fill((90, 220, 255, 140))
        self.surf.blit(tint, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
        self.x = x
        self.y = y
        self.alpha = 210
        self.decay = 26

    def update(self) -> bool:
        self.alpha -= self.decay
        return self.alpha > 0

    def draw(self, surface: pygame.Surface, camera_offset: tuple[float, float]):
        if self.alpha <= 0:
            return
        draw_x = int(self.x - camera_offset[0])
        draw_y = int(self.y - camera_offset[1])
        s = self.surf.copy()
        s.set_alpha(max(0, self.alpha))
        surface.blit(s, (draw_x, draw_y))
