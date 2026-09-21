"""
Subtle atmospheric ambiance and vignette engine.
Keeps the cavern bright, crisp, and readable while providing soft glowing halos
for soul vessels, crystals, and portals without intrusive dark overlays.
"""

import math
import pygame
from src.settings import WINDOW_WIDTH, WINDOW_HEIGHT

class LightingEngine:
    def __init__(self, width: int = WINDOW_WIDTH, height: int = WINDOW_HEIGHT):
        self.width = width
        self.height = height
        self.vignette_surf = self._create_subtle_vignette(width, height)
        self.bloom_surf = pygame.Surface((width, height), pygame.SRCALPHA)
        self._cache = {}

    def _create_subtle_vignette(self, w: int, h: int) -> pygame.Surface:
        """Light artistic darkening around the outer screen border."""
        surf = pygame.Surface((w, h), pygame.SRCALPHA)
        cx, cy = w // 2, h // 2
        max_dist = math.hypot(cx, cy)
        steps = 14
        for i in range(steps):
            ratio = i / steps
            dist = max_dist * (0.65 + 0.35 * ratio)
            alpha = int(45 * (ratio ** 2.0))
            rect = pygame.Rect(cx - dist, cy - dist * (h / w), dist * 2, dist * 2 * (h / w))
            pygame.draw.ellipse(surf, (0, 0, 0, alpha), rect, int(max_dist / steps) + 2)
        return surf

    def begin_frame(self):
        self.bloom_surf.fill((0, 0, 0, 0))

    def add_light(self, screen_x: float, screen_y: float, radius: int, color: tuple[int, int, int], intensity: int = 120):
        """Draws soft glowing color bloom."""
        key = (radius, color)
        if key not in self._cache:
            size = radius * 2
            s = pygame.Surface((size, size), pygame.SRCALPHA)
            steps = 12
            for i in range(steps, 0, -1):
                r = int(radius * (i / steps))
                frac = 1.0 - (i / steps)
                alpha = int(intensity * (frac ** 1.8))
                pygame.draw.circle(s, (*color, alpha), (radius, radius), r)
            self._cache[key] = s

        light_img = self._cache[key]
        self.bloom_surf.blit(light_img, (int(screen_x - radius), int(screen_y - radius)), special_flags=pygame.BLEND_ADD)

    def draw(self, target_surface: pygame.Surface):
        target_surface.blit(self.bloom_surf, (0, 0))
        target_surface.blit(self.vignette_surf, (0, 0))
