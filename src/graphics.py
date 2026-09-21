"""
High-fidelity procedural pixel art for Hollow Knight & Silksong:
The Knight, Hornet, Bench, Water pools, Gothic masonry, and Boss.
"""

import math
import pygame
from src.settings import (
    TILE_SIZE,
    COLOR_BG_DEEP,
    COLOR_BG_CYAN,
    COLOR_STONE_DARK,
    COLOR_STONE_LIGHT,
    COLOR_STONE_BORDER,
    COLOR_SPIKE_METAL,
    COLOR_MASK_BONE,
    COLOR_MASK_EMPTY,
    COLOR_SOUL_CYAN,
    COLOR_SOUL_WHITE,
    COLOR_SILK_RED,
    COLOR_GEO_GOLD,
    COLOR_BENCH_WOOD,
    COLOR_BENCH_IRON,
    COLOR_WATER,
    COLOR_WATER_SURFACE
)

def create_hornet_sprite(active_slash: bool = False, slash_dir: str = 'forward',
                         facing_right: bool = True, is_sitting: bool = False) -> pygame.Surface:
    """
    Renders Hornet (Silksong):
    Tall curved needle horns, bone mask, flowing scarlet red cloak, and silk needle weapon.
    """
    w, h = 44, 56
    surf = pygame.Surface((w, h), pygame.SRCALPHA)
    cx, cy = w // 2, h // 2

    if is_sitting:
        # Cozy sitting pose on bench
        # Red dress draped on bench
        pygame.draw.polygon(surf, COLOR_SILK_RED, [(cx - 8, cy + 6), (cx + 8, cy + 6), (cx + 10, cy + 22), (cx - 10, cy + 22)])
        # Head with tall horns
        head_y = cy - 8
        pygame.draw.ellipse(surf, COLOR_MASK_BONE, (cx - 7, head_y, 14, 16))
        # Left tall horn
        pygame.draw.polygon(surf, COLOR_MASK_BONE, [(cx - 4, head_y + 2), (cx - 11, head_y - 18), (cx - 8, head_y - 18), (cx - 1, head_y)])
        # Right tall horn
        pygame.draw.polygon(surf, COLOR_MASK_BONE, [(cx + 4, head_y + 2), (cx + 11, head_y - 18), (cx + 8, head_y - 18), (cx + 1, head_y)])
        # Black eyes
        pygame.draw.ellipse(surf, (15, 17, 22), (cx - 5, head_y + 5, 4, 7))
        pygame.draw.ellipse(surf, (15, 17, 22), (cx + 1, head_y + 5, 4, 7))
        # Needle resting across lap
        pygame.draw.line(surf, (225, 235, 245), (cx - 14, cy + 14), (cx + 14, cy + 14), 2)
        return surf

    # 1. Void Body
    pygame.draw.ellipse(surf, (16, 18, 24), (cx - 6, cy + 4, 12, 18))

    # 2. Silken Needle (Sword/Needle with thread hole)
    needle_len = 28
    if active_slash:
        if slash_dir == 'up':
            pts = [(cx + 4, cy - 2), (cx + 4, cy - 2 - needle_len), (cx + 2, cy - 2 - needle_len)]
        elif slash_dir == 'down':
            pts = [(cx + 4, cy + 12), (cx + 4, cy + 12 + needle_len), (cx + 2, cy + 12 + needle_len)]
        else:
            pts = [(cx + 8, cy + 4), (cx + 8 + needle_len, cy + 4), (cx + 8 + needle_len, cy + 2)]
    else:
        pts = [(cx + 6, cy + 4), (cx + 14, cy + 22), (cx + 11, cy + 22)]

    pygame.draw.polygon(surf, (230, 240, 250), pts)
    pygame.draw.polygon(surf, (150, 165, 185), pts, 1)

    # 3. Hornet's Tall Horned Bone Mask
    head_y = cy - 12
    head_w, head_h = 16, 18
    head_rect = pygame.Rect(cx - head_w // 2, head_y, head_w, head_h)
    pygame.draw.ellipse(surf, COLOR_MASK_BONE, head_rect)
    pygame.draw.ellipse(surf, (180, 180, 175), head_rect, 1)

    # Left Tall Curved Horn
    l_horn = [(cx - 4, head_y + 2), (cx - 12, head_y - 22), (cx - 8, head_y - 22), (cx - 1, head_y)]
    pygame.draw.polygon(surf, COLOR_MASK_BONE, l_horn)
    pygame.draw.polygon(surf, (180, 180, 175), l_horn, 1)

    # Right Tall Curved Horn
    r_horn = [(cx + 4, head_y + 2), (cx + 12, head_y - 22), (cx + 8, head_y - 22), (cx + 1, head_y)]
    pygame.draw.polygon(surf, COLOR_MASK_BONE, r_horn)
    pygame.draw.polygon(surf, (180, 180, 175), r_horn, 1)

    # Hollow Black Insect Eyes
    pygame.draw.ellipse(surf, (15, 17, 22), (cx - 6, head_y + 6, 4, 7))
    pygame.draw.ellipse(surf, (15, 17, 22), (cx + 2, head_y + 6, 4, 7))

    if not facing_right:
        surf = pygame.transform.flip(surf, True, False)

    return surf

def create_bench_surface(width: int = 68, height: int = 36) -> pygame.Surface:
    """The iconic Hollow Knight antique iron and wood resting bench."""
    surf = pygame.Surface((width, height), pygame.SRCALPHA)

    # Iron armrests and legs
    iron_color = (65, 75, 95)
    iron_hl = (120, 135, 160)
    # Left & right decorative legs
    for lx in [8, width - 14]:
        pygame.draw.rect(surf, iron_color, (lx, 16, 6, 20), border_radius=2)
        pygame.draw.rect(surf, iron_hl, (lx, 16, 6, 20), 1, border_radius=2)

    # Wooden slats (seat)
    wood_color = (115, 65, 45)
    wood_shadow = (75, 40, 25)
    wood_hl = (150, 90, 60)
    seat_rect = pygame.Rect(4, 16, width - 8, 8)
    pygame.draw.rect(surf, wood_color, seat_rect, border_radius=3)
    pygame.draw.rect(surf, wood_shadow, seat_rect, 1, border_radius=3)
    pygame.draw.line(surf, wood_hl, (6, 17), (width - 10, 17), 1)

    # Ornate Backrest
    back_rect = pygame.Rect(6, 4, width - 12, 12)
    pygame.draw.rect(surf, iron_color, back_rect, 2, border_radius=4)
    # Backrest scrollwork / filigree
    for sx in [18, width // 2, width - 20]:
        pygame.draw.circle(surf, iron_color, (sx, 10), 4, 1)

    return surf

def create_water_surface(size: int = TILE_SIZE, anim_tick: int = 0) -> pygame.Surface:
    """Translucent animated water pool block with rippling surface."""
    surf = pygame.Surface((size, size), pygame.SRCALPHA)
    # Deep blue translucent body
    surf.fill((*COLOR_WATER, 175))

    # Animated sinusoidal wave on surface
    for x in range(size):
        wave = math.sin((x + anim_tick * 1.5) * 0.25) * 2.5
        # Top surface highlight
        pygame.draw.line(surf, (*COLOR_WATER_SURFACE, 230), (x, int(2 + wave)), (x, int(4 + wave)), 2)
        # Inner light caustics
        if (x + anim_tick) % 12 < 4:
            pygame.draw.line(surf, (120, 220, 255, 60), (x, int(10 + wave)), (x, size - 4), 1)

    return surf

def create_tile_hallownest(size: int = TILE_SIZE) -> pygame.Surface:
    """Gothic ancient Hallownest stone brick with cracks and bioluminescent seams."""
    surf = pygame.Surface((size, size))
    surf.fill(COLOR_STONE_DARK)

    half = size // 2
    pygame.draw.rect(surf, (20, 24, 32), (0, 0, size, size), 1)
    pygame.draw.line(surf, (20, 24, 32), (0, half), (size, half), 2)
    pygame.draw.line(surf, (20, 24, 32), (half, 0), (half, half), 2)
    pygame.draw.line(surf, (20, 24, 32), (size // 4, half), (size // 4, size), 2)
    pygame.draw.line(surf, (20, 24, 32), (3 * size // 4, half), (3 * size // 4, size), 2)

    hl = (45, 54, 68)
    pygame.draw.line(surf, hl, (2, 2), (half - 2, 2), 1)
    pygame.draw.line(surf, hl, (half + 2, 2), (size - 2, 2), 1)
    pygame.draw.line(surf, hl, (2, half + 2), (size // 4 - 2, half + 2), 1)

    pygame.draw.line(surf, (50, 140, 165), (6, half - 4), (16, half - 4), 1)
    pygame.draw.line(surf, (80, 200, 235), (10, half - 7), (10, half - 1), 1)

    for x in range(0, size, 4):
        h = 3 + (x * 7) % 5
        pygame.draw.line(surf, (35, 75, 70), (x, 0), (x + 1, h), 2)
        pygame.draw.line(surf, (60, 150, 140), (x, 0), (x, 2), 1)

    return surf

def create_husk_sprite(frame_idx: int, stomped: bool = False, hit_flash: bool = False) -> pygame.Surface:
    w, h = 38, 42
    surf = pygame.Surface((w, h), pygame.SRCALPHA)
    if hit_flash:
        pygame.draw.ellipse(surf, (255, 255, 255), (4, 4, 30, 34))
        return surf

    bob = int(math.sin(frame_idx * 0.2) * 2)
    pygame.draw.line(surf, (25, 20, 28), (14, 28 + bob), (10, 40), 3)
    pygame.draw.line(surf, (25, 20, 28), (24, 28 + bob), (28, 40), 3)

    body_rect = pygame.Rect(8, 12 + bob, 22, 22)
    pygame.draw.ellipse(surf, (72, 58, 70), body_rect)
    pygame.draw.ellipse(surf, (42, 32, 40), body_rect, 2)
    pygame.draw.line(surf, (50, 38, 48), (10, 18 + bob), (28, 18 + bob), 2)
    pygame.draw.line(surf, (50, 38, 48), (11, 24 + bob), (27, 24 + bob), 2)

    mask_rect = pygame.Rect(11, 6 + bob, 16, 16)
    pygame.draw.ellipse(surf, (195, 190, 180), mask_rect)
    pygame.draw.ellipse(surf, (140, 135, 125), mask_rect, 1)

    pygame.draw.line(surf, (140, 135, 125), (14, 6 + bob), (10, 0 + bob), 2)
    pygame.draw.line(surf, (140, 135, 125), (22, 6 + bob), (26, 0 + bob), 2)

    for ex in [15, 21]:
        pygame.draw.circle(surf, (255, 120, 20, 90), (ex, 12 + bob), 5)
        pygame.draw.circle(surf, (255, 140, 20), (ex, 12 + bob), 3)
        pygame.draw.circle(surf, (255, 230, 100), (ex, 12 + bob), 1)

    return surf

def create_vengefly_sprite(frame_idx: int, hit_flash: bool = False) -> pygame.Surface:
    w, h = 38, 34
    surf = pygame.Surface((w, h), pygame.SRCALPHA)
    if hit_flash:
        pygame.draw.ellipse(surf, (255, 255, 255), (6, 6, 26, 22))
        return surf

    wing_phase = math.sin(frame_idx * 0.9) * 8
    wing_surf = pygame.Surface((22, 16), pygame.SRCALPHA)
    pygame.draw.ellipse(wing_surf, (180, 230, 255, 120), (0, 0, 22, 16))
    pygame.draw.ellipse(wing_surf, (255, 255, 255, 160), (3, 2, 16, 10))
    surf.blit(wing_surf, (8, int(4 - wing_phase)))

    body_rect = pygame.Rect(10, 12, 18, 14)
    pygame.draw.ellipse(surf, (48, 56, 72), body_rect)
    pygame.draw.ellipse(surf, (28, 34, 46), body_rect, 2)
    pygame.draw.line(surf, (68, 78, 98), (14, 14), (14, 24), 2)
    pygame.draw.line(surf, (68, 78, 98), (19, 14), (19, 24), 2)

    pygame.draw.polygon(surf, (190, 205, 225), [(18, 25), (20, 25), (19, 31)])

    pygame.draw.circle(surf, (255, 120, 10, 100), (14, 17), 5)
    pygame.draw.circle(surf, (255, 140, 20), (14, 17), 3)
    pygame.draw.circle(surf, (255, 240, 120), (14, 17), 1)

    return surf

def create_boss_sprite(frame_idx: int, attacking: bool = False, hit_flash: bool = False) -> pygame.Surface:
    w, h = 84, 88
    surf = pygame.Surface((w, h), pygame.SRCALPHA)
    if hit_flash:
        pygame.draw.ellipse(surf, (255, 255, 255), (10, 8, 64, 72))
        return surf

    bob = int(math.sin(frame_idx * 0.15) * 3)

    club_x = 64 if not attacking else 54
    club_y = 28 + bob if not attacking else 48
    pygame.draw.rect(surf, (75, 80, 95), (club_x, club_y, 14, 46), border_radius=3)
    pygame.draw.rect(surf, (130, 140, 160), (club_x - 1, club_y + 6, 16, 8))
    pygame.draw.polygon(surf, (210, 220, 235), [(club_x + 14, club_y + 10), (club_x + 24, club_y + 14), (club_x + 14, club_y + 18)])
    pygame.draw.polygon(surf, (210, 220, 235), [(club_x + 14, club_y + 26), (club_x + 24, club_y + 30), (club_x + 14, club_y + 34)])

    body_rect = pygame.Rect(16, 24 + bob, 50, 54)
    pygame.draw.ellipse(surf, (56, 48, 66), body_rect)
    pygame.draw.ellipse(surf, (34, 28, 42), body_rect, 3)

    mask_rect = pygame.Rect(26, 12 + bob, 32, 28)
    pygame.draw.ellipse(surf, COLOR_MASK_BONE, mask_rect)
    pygame.draw.ellipse(surf, (175, 175, 170), mask_rect, 2)

    pygame.draw.polygon(surf, COLOR_MASK_BONE, [(28, 16 + bob), (14, 0 + bob), (32, 10 + bob)])
    pygame.draw.polygon(surf, COLOR_MASK_BONE, [(54, 10 + bob), (70, 0 + bob), (58, 16 + bob)])

    pygame.draw.ellipse(surf, (14, 14, 18), (32, 22 + bob, 7, 9))
    pygame.draw.circle(surf, (255, 120, 0, 100), (35, 26 + bob), 5)
    pygame.draw.circle(surf, (255, 140, 0), (35, 26 + bob), 3)

    pygame.draw.ellipse(surf, (14, 14, 18), (45, 22 + bob, 7, 9))
    pygame.draw.circle(surf, (255, 120, 0, 100), (48, 26 + bob), 5)
    pygame.draw.circle(surf, (255, 140, 0), (48, 26 + bob), 3)

    return surf

def create_mask_icon(filled: bool, size: int = 30) -> pygame.Surface:
    surf = pygame.Surface((size, size), pygame.SRCALPHA)
    if filled:
        pygame.draw.ellipse(surf, COLOR_MASK_BONE, (3, 3, size - 6, size - 4))
        pygame.draw.ellipse(surf, (175, 175, 170), (3, 3, size - 6, size - 4), 2)
        pygame.draw.ellipse(surf, (18, 20, 26), (7, 10, 5, 8))
        pygame.draw.ellipse(surf, (18, 20, 26), (size - 12, 10, 5, 8))
        pygame.draw.polygon(surf, COLOR_MASK_BONE, [(6, 6), (3, 0), (10, 4)])
        pygame.draw.polygon(surf, COLOR_MASK_BONE, [(size - 7, 6), (size - 4, 0), (size - 11, 4)])
    else:
        pygame.draw.ellipse(surf, COLOR_MASK_EMPTY, (3, 3, size - 6, size - 4))
        pygame.draw.ellipse(surf, (24, 26, 32), (3, 3, size - 6, size - 4), 2)
        pygame.draw.line(surf, (18, 18, 22), (6, 6), (size - 6, size - 6), 2)
    return surf

def create_soul_vessel(soul: float, max_soul: float, is_hornet: bool = False, size: int = 62) -> pygame.Surface:
    """Soul Vessel (Knight) or Silk Spool (Hornet)."""
    surf = pygame.Surface((size, size), pygame.SRCALPHA)
    cx, cy = size // 2, size // 2
    r = size // 2 - 4

    frame_color = (75, 25, 35) if is_hornet else (22, 26, 36)
    border_color = (160, 55, 70) if is_hornet else (55, 68, 88)
    liquid_color = COLOR_SILK_RED if is_hornet else COLOR_SOUL_CYAN

    pygame.draw.circle(surf, frame_color, (cx, cy), r)
    pygame.draw.circle(surf, border_color, (cx, cy), r, 3)

    ratio = max(0.0, min(1.0, soul / max_soul))
    if ratio > 0.01:
        soul_h = int((r * 2) * ratio)
        mask_clip = pygame.Surface((r * 2, r * 2), pygame.SRCALPHA)
        pygame.draw.circle(mask_clip, liquid_color, (r, r), r - 3)
        pygame.draw.circle(mask_clip, COLOR_SOUL_WHITE, (r, r), int((r - 3) * ratio * 0.75))
        surf.blit(mask_clip, (cx - r, cy - r), area=pygame.Rect(0, 2 * r - soul_h, 2 * r, soul_h))

    pygame.draw.ellipse(surf, (12, 15, 22), (cx - 4, cy - 9, 8, 18))
    if ratio >= 0.33:
        pygame.draw.circle(surf, COLOR_SOUL_WHITE, (cx, cy), 3)

    return surf

def create_gradient_surface(width: int, height: int, top_color: tuple, bot_color: tuple) -> pygame.Surface:
    surf = pygame.Surface((width, height))
    for y in range(height):
        ratio = y / max(1, height - 1)
        r = int(top_color[0] + (bot_color[0] - top_color[0]) * ratio)
        g = int(top_color[1] + (bot_color[1] - top_color[1]) * ratio)
        b = int(top_color[2] + (bot_color[2] - top_color[2]) * ratio)
        pygame.draw.line(surf, (r, g, b), (0, y), (width, y))
    return surf

def create_tile_moving_platform(width: int = TILE_SIZE * 2, height: int = 14) -> pygame.Surface:
    surf = pygame.Surface((width, height), pygame.SRCALPHA)
    pygame.draw.rect(surf, (34, 40, 52), (0, 0, width, height), border_radius=3)
    pygame.draw.rect(surf, (58, 70, 88), (0, 0, width, height), 2, border_radius=3)
    pygame.draw.line(surf, (100, 230, 255), (8, height // 2), (width - 8, height // 2), 2)
    return surf

def create_spikes(direction: str = 'up', size: int = TILE_SIZE) -> pygame.Surface:
    surf = pygame.Surface((size, size), pygame.SRCALPHA)
    num = 3
    step = size / num
    spike_dark = (42, 45, 54)
    spike_edge = (155, 170, 190)
    spike_hl = (210, 225, 240)

    if direction == 'up':
        for i in range(num):
            x1 = i * step
            x2 = (i + 1) * step
            xm = (x1 + x2) / 2
            pygame.draw.polygon(surf, spike_dark, [(x1, size), (x2, size), (xm, 4)])
            pygame.draw.polygon(surf, spike_edge, [(x1, size), (xm, 4), (xm, size)])
            pygame.draw.line(surf, spike_hl, (x1, size), (xm, 4), 1)
    elif direction == 'down':
        for i in range(num):
            x1 = i * step
            x2 = (i + 1) * step
            xm = (x1 + x2) / 2
            pygame.draw.polygon(surf, spike_dark, [(x1, 0), (x2, 0), (xm, size - 4)])
            pygame.draw.polygon(surf, spike_edge, [(x1, 0), (xm, size - 4), (xm, 0)])
            pygame.draw.line(surf, spike_hl, (x1, 0), (xm, size - 4), 1)
    elif direction == 'left':
        for i in range(num):
            y1 = i * step
            y2 = (i + 1) * step
            ym = (y1 + y2) / 2
            pygame.draw.polygon(surf, spike_dark, [(size, y1), (size, y2), (4, ym)])
            pygame.draw.polygon(surf, spike_edge, [(size, y1), (4, ym), (size, ym)])
    elif direction == 'right':
        for i in range(num):
            y1 = i * step
            y2 = (i + 1) * step
            ym = (y1 + y2) / 2
            pygame.draw.polygon(surf, spike_dark, [(0, y1), (0, y2), (size - 4, ym)])
            pygame.draw.polygon(surf, spike_edge, [(0, y1), (size - 4, ym), (0, ym)])
    return surf

def create_coin_frames(radius: int = 11) -> list[pygame.Surface]:
    frames = []
    size = radius * 2 + 4
    cx, cy = size // 2, size // 2
    for i in range(8):
        angle = (i / 8.0) * math.pi
        w_factor = abs(math.cos(angle))
        surf = pygame.Surface((size, size), pygame.SRCALPHA)
        w = max(3, int(radius * w_factor))
        h = radius
        pts = [(cx, cy - h), (cx + w, cy), (cx, cy + h), (cx - w, cy)]
        pygame.draw.polygon(surf, (255, 215, 80), pts)
        pygame.draw.polygon(surf, (190, 150, 40), pts, 1)
        if w > 3:
            inner_pts = [(cx, cy - h + 3), (cx + w - 2, cy), (cx, cy + h - 3), (cx - w + 2, cy)]
            pygame.draw.polygon(surf, (255, 245, 180), inner_pts)
        frames.append(surf)
    return frames

def create_portal_frame(angle: float, size: int = 56) -> pygame.Surface:
    surf = pygame.Surface((size, size), pygame.SRCALPHA)
    cx, cy = size // 2, size // 2
    pygame.draw.circle(surf, (64, 224, 208, 60), (cx, cy), size // 2 - 2)
    for offset in [0, math.pi / 2, math.pi, 3 * math.pi / 2]:
        a = angle + offset
        px = cx + int(math.cos(a) * 16)
        py = cy + int(math.sin(a) * 16)
        pygame.draw.circle(surf, (100, 230, 255), (px, py), 7)
        pygame.draw.circle(surf, (240, 250, 255), (px, py), 4)
    pygame.draw.circle(surf, (255, 255, 255), (cx, cy), 6)
    return surf
