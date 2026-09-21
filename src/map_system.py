"""
In-game Hallownest Map System.
Pressing [TAB] or [M] opens an interactive world map showing chambers,
benches, water pools, crystals, and the Knight/Hornet's current position.
"""

import math
import pygame
from src.settings import (
    WINDOW_WIDTH,
    WINDOW_HEIGHT,
    COLOR_UI_TEXT,
    COLOR_UI_SHADOW,
    COLOR_SOUL_CYAN,
    COLOR_SILK_RED,
    COLOR_GEO_GOLD,
    COLOR_MASK_BONE
)

class MapSystem:
    def __init__(self):
        self.is_open = False
        self.visited_stages = {0}  # Tracks explored stages
        self.stage_metadata = [
            {"id": 0, "name": "King's Pass", "desc": "The desolate entrance to Hallownest", "grid": (0, 0), "color": (50, 65, 85)},
            {"id": 1, "name": "Forgotten Crossroads", "desc": "Winding caverns of the ancient highway", "grid": (1, 0), "color": (40, 55, 75)},
            {"id": 2, "name": "Greenpath", "desc": "Overgrown waterways and acidic flora", "grid": (0, 1), "color": (35, 70, 55)},
            {"id": 3, "name": "Fungal Wastes", "desc": "Bouncy spore caverns and deep chasms", "grid": (1, 1), "color": (65, 55, 45)},
            {"id": 4, "name": "City of Tears", "desc": "Gothic capital beneath endless rain", "grid": (2, 1), "color": (45, 55, 80)},
            {"id": 5, "name": "The Ancient Basin", "desc": "Grand Arena of the Great Husk Guard", "grid": (2, 2), "color": (60, 40, 50)},
        ]

    def mark_stage_visited(self, stage_idx: int):
        self.visited_stages.add(stage_idx)

    def toggle(self):
        self.is_open = not self.is_open

    def draw(self, surface: pygame.Surface, current_stage_idx: int, character: str, anim_tick: int, font_large, font_mid, font_small):
        if not self.is_open:
            return

        # Dark parchment overlay
        veil = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.SRCALPHA)
        veil.fill((8, 12, 20, 235))
        surface.blit(veil, (0, 0))

        # Map Frame / Border
        mw, mh = 960, 560
        mx = (WINDOW_WIDTH - mw) // 2
        my = (WINDOW_HEIGHT - mh) // 2

        map_card = pygame.Surface((mw, mh), pygame.SRCALPHA)
        map_card.fill((16, 22, 34, 245))
        pygame.draw.rect(map_card, (70, 95, 125), (0, 0, mw, mh), 2, border_radius=16)
        # Inner decorative parchment border
        pygame.draw.rect(map_card, (30, 42, 58), (8, 8, mw - 16, mh - 16), 1, border_radius=12)
        surface.blit(map_card, (mx, my))

        # Header Title
        title_surf = font_large.render("HALLOWNEST WORLD MAP", True, COLOR_MASK_BONE)
        title_shadow = font_large.render("HALLOWNEST WORLD MAP", True, COLOR_UI_SHADOW)
        surface.blit(title_shadow, (WINDOW_WIDTH // 2 - title_surf.get_width() // 2 + 2, my + 26))
        surface.blit(title_surf, (WINDOW_WIDTH // 2 - title_surf.get_width() // 2, my + 24))

        sub_surf = font_small.render("Press [TAB], [M], or [ESC] to Close Map", True, (160, 190, 215))
        surface.blit(sub_surf, (WINDOW_WIDTH // 2 - sub_surf.get_width() // 2, my + 76))

        # Draw Grid Chambers
        cell_w = 260
        cell_h = 105
        grid_origin_x = mx + 90
        grid_origin_y = my + 120

        # Draw connecting tunnel lines between adjacent discovered rooms
        tunnel_color = (60, 80, 110)
        # King's Pass -> Crossroads
        pygame.draw.line(surface, tunnel_color, (grid_origin_x + cell_w, grid_origin_y + cell_h // 2),
                         (grid_origin_x + cell_w + 40, grid_origin_y + cell_h // 2), 4)
        # Crossroads -> Fungal
        pygame.draw.line(surface, tunnel_color, (grid_origin_x + cell_w + 40 + cell_w // 2, grid_origin_y + cell_h),
                         (grid_origin_x + cell_w + 40 + cell_w // 2, grid_origin_y + cell_h + 35), 4)
        # Greenpath -> Fungal
        pygame.draw.line(surface, tunnel_color, (grid_origin_x + cell_w, grid_origin_y + cell_h + 35 + cell_h // 2),
                         (grid_origin_x + cell_w + 40, grid_origin_y + cell_h + 35 + cell_h // 2), 4)
        # Fungal -> City
        pygame.draw.line(surface, tunnel_color, (grid_origin_x + cell_w * 2 + 40, grid_origin_y + cell_h + 35 + cell_h // 2),
                         (grid_origin_x + cell_w * 2 + 80, grid_origin_y + cell_h + 35 + cell_h // 2), 4)
        # City -> Basin / Arena
        pygame.draw.line(surface, tunnel_color, (grid_origin_x + cell_w * 2 + 80 + cell_w // 2, grid_origin_y + (cell_h + 35) * 2),
                         (grid_origin_x + cell_w * 2 + 80 + cell_w // 2, grid_origin_y + (cell_h + 35) * 2 + 35), 4)

        # Draw Chambers
        for meta in self.stage_metadata:
            gx, gy = meta["grid"]
            cx = grid_origin_x + gx * (cell_w + 40)
            cy = grid_origin_y + gy * (cell_h + 35)
            is_current = (current_stage_idx == meta["id"])
            is_discovered = (meta["id"] in self.visited_stages)

            chamber_surf = pygame.Surface((cell_w, cell_h), pygame.SRCALPHA)

            if is_discovered:
                chamber_surf.fill((*meta["color"], 220))
                border_color = (100, 230, 255) if is_current else (70, 95, 125)
                pygame.draw.rect(chamber_surf, border_color, (0, 0, cell_w, cell_h), 3 if is_current else 1, border_radius=8)

                # Room Name
                name_col = (255, 255, 255) if is_current else (200, 215, 230)
                n_s = font_mid.render(meta["name"], True, name_col)
                chamber_surf.blit(n_s, (14, 12))

                # Chamber features icons (Bench, Water, Boss)
                features_str = ""
                if meta["id"] in (0, 1, 3, 4):
                    features_str += "[Bench] "
                if meta["id"] in (1, 2, 4):
                    features_str += "[Water] "
                if meta["id"] == 5:
                    features_str += "[BOSS ARENA] "
                f_s = font_small.render(features_str, True, COLOR_GEO_GOLD)
                chamber_surf.blit(f_s, (14, 42))

                d_s = font_small.render(meta["desc"][:34] + "...", True, (140, 165, 185))
                chamber_surf.blit(d_s, (14, 70))
            else:
                # Undiscovered chamber fog
                chamber_surf.fill((20, 26, 36, 160))
                pygame.draw.rect(chamber_surf, (40, 50, 68), (0, 0, cell_w, cell_h), 1, border_radius=8)
                u_s = font_mid.render("??? Unexplored", True, (90, 105, 125))
                chamber_surf.blit(u_s, (cell_w // 2 - u_s.get_width() // 2, cell_h // 2 - u_s.get_height() // 2))

            surface.blit(chamber_surf, (cx, cy))

            # Draw glowing player head marker on current room
            if is_current:
                pulse = abs(math.sin(anim_tick * 0.1))
                pin_x = cx + cell_w - 28
                pin_y = cy + 24
                # Glowing halo
                marker_color = COLOR_SILK_RED if character == 'hornet' else COLOR_SOUL_CYAN
                pygame.draw.circle(surface, (*marker_color, int(120 + 100 * pulse)), (pin_x, pin_y), int(12 + 4 * pulse))
                # Core bone mask
                pygame.draw.circle(surface, COLOR_MASK_BONE, (pin_x, pin_y), 8)
                pygame.draw.circle(surface, (15, 17, 24), (pin_x - 3, pin_y - 1), 2)
                pygame.draw.circle(surface, (15, 17, 24), (pin_x + 3, pin_y - 1), 2)

        # Legend at bottom
        legend_y = my + mh - 42
        legend_text = "CURRENT LOCATION: (Glowing Pin)  |  BENCHES: Save & Full Heal  |  BOSS: The Ancient Basin"
        l_s = font_small.render(legend_text, True, (175, 200, 220))
        surface.blit(l_s, (WINDOW_WIDTH // 2 - l_s.get_width() // 2, legend_y))
