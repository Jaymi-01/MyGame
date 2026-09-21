"""
Hollow Knight & Silksong User Interface:
- Character Select Screen (The Knight vs Hornet)
- Dynamic Soul Vessel / Silk Spool
- Bench interaction prompts and resting status
- Healing feedback progress
- Boss Health Bar and Game State overlays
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
from src.graphics import create_mask_icon, create_soul_vessel

class UIManager:
    def __init__(self):
        pygame.font.init()
        font_name = pygame.font.match_font('consolas') or pygame.font.match_font('couriernew')
        self.font_large = pygame.font.Font(font_name, 46) if font_name else pygame.font.SysFont(None, 50)
        self.font_mid = pygame.font.Font(font_name, 24) if font_name else pygame.font.SysFont(None, 28)
        self.font_small = pygame.font.Font(font_name, 17) if font_name else pygame.font.SysFont(None, 19)

        self.mask_full = create_mask_icon(True, 30)
        self.mask_empty = create_mask_icon(False, 30)

    def draw_text_with_shadow(self, surface: pygame.Surface, text: str, font: pygame.font.Font,
                              pos: tuple[int, int], color: tuple = COLOR_UI_TEXT, center: bool = False):
        shadow_surf = font.render(text, True, COLOR_UI_SHADOW)
        text_surf = font.render(text, True, color)
        x, y = pos
        if center:
            x -= text_surf.get_width() // 2
            y -= text_surf.get_height() // 2
        surface.blit(shadow_surf, (x + 2, y + 2))
        surface.blit(text_surf, (x, y))

    def draw_hud(self, surface: pygame.Surface, health: int, max_health: int, soul: float, max_soul: float,
                 geo: int, level_idx: int, total_levels: int, character: str = 'knight',
                 is_near_bench: bool = False, is_sitting: bool = False,
                 feedback_msg: str = "", boss=None, control_scheme: str = 'hollow_knight'):
        # 1. Soul Vessel / Silk Spool
        is_hornet = (character == 'hornet')
        vessel_surf = create_soul_vessel(soul, max_soul, is_hornet, 62)
        surface.blit(vessel_surf, (20, 18))

        # 2. HP Masks row
        for i in range(max_health):
            mask = self.mask_full if i < health else self.mask_empty
            surface.blit(mask, (92 + i * 34, 28))

        # 3. Geo Counter & Character Name
        char_title = "HORNET" if is_hornet else "THE KNIGHT"
        char_color = COLOR_SILK_RED if is_hornet else COLOR_SOUL_CYAN
        self.draw_text_with_shadow(surface, char_title, self.font_small, (96, 62), color=char_color)
        self.draw_text_with_shadow(surface, f"{geo:03d} Geo", self.font_small, (205, 62), color=COLOR_GEO_GOLD)

        # 4. Level indicator (6 Expansive Stages)
        area_names = [
            "King's Pass",
            "Forgotten Crossroads",
            "Greenpath",
            "Fungal Wastes",
            "City of Tears",
            "The Ancient Basin"
        ]
        area_title = area_names[min(level_idx, len(area_names) - 1)]
        self.draw_text_with_shadow(surface, f"STAGE {level_idx + 1}: {area_title.upper()}", self.font_mid,
                                   (WINDOW_WIDTH - 24 - self.font_mid.size(f"STAGE {level_idx + 1}: {area_title.upper()}")[0], 24),
                                   color=(210, 235, 250))

        # 5. Bench Prompts
        if is_sitting:
            self.draw_text_with_shadow(surface, "[RESTING AT BENCH] Masks & SOUL Restored! Press MOVE or JUMP to stand.",
                                       self.font_mid, (WINDOW_WIDTH // 2, 80), color=(140, 245, 180), center=True)
        elif is_near_bench:
            bench_key = "UP" if control_scheme == 'hollow_knight' else "W"
            self.draw_text_with_shadow(surface, f"Press [{bench_key}] to Rest at Bench (Save & Full Heal)",
                                       self.font_mid, (WINDOW_WIDTH // 2, 80), color=(255, 235, 140), center=True)

        # 6. Healing / Ability Feedback Banner
        if feedback_msg:
            self.draw_text_with_shadow(surface, feedback_msg, self.font_mid,
                                       (WINDOW_WIDTH // 2, 115), color=(255, 235, 130), center=True)

        # 7. Boss Bar
        if boss and not boss.dead:
            bar_w = 440
            bar_h = 16
            bx = WINDOW_WIDTH // 2 - bar_w // 2
            by = 38
            pygame.draw.rect(surface, (20, 22, 30), (bx - 3, by - 3, bar_w + 6, bar_h + 6), border_radius=4)
            pygame.draw.rect(surface, (100, 110, 130), (bx - 3, by - 3, bar_w + 6, bar_h + 6), 2, border_radius=4)
            hp_ratio = max(0.0, boss.hp / boss.max_hp)
            fill_w = int(bar_w * hp_ratio)
            if fill_w > 0:
                pygame.draw.rect(surface, (231, 76, 60), (bx, by, fill_w, bar_h), border_radius=2)
                pygame.draw.rect(surface, (255, 140, 140), (bx, by, fill_w, 4))
            self.draw_text_with_shadow(surface, "GREAT HUSK GUARD", self.font_small,
                                       (WINDOW_WIDTH // 2, by - 14), color=COLOR_MASK_BONE, center=True)

        # 8. Bottom Controls Guide (Distinct & Conflict-Free!)
        if control_scheme == 'hollow_knight':
            ctrl_text = "[F1] HOLLOW KNIGHT: Move: Arrows | Jump: Z/Space | Attack: X | Dash: C | Heal: Hold A | Spell: S/D/F | Map: Tab"
        else:
            ctrl_text = "[F1] WASD: Move: A/D | Jump: Space | Attack: J (LMB) | Dash: K/Shift (RMB) | Heal: Hold E/Q | Spell: U | Map: Tab"
        self.draw_text_with_shadow(surface, ctrl_text, self.font_small, (WINDOW_WIDTH // 2, WINDOW_HEIGHT - 20),
                                   color=(200, 225, 245), center=True)

    def draw_title_screen(self, surface: pygame.Surface, selected_character: str, anim_tick: int, control_scheme: str = 'hollow_knight'):
        card = pygame.Surface((920, 540), pygame.SRCALPHA)
        card.fill((12, 16, 28, 240))
        pygame.draw.rect(card, (70, 190, 230), (0, 0, 920, 540), 3, border_radius=18)
        surface.blit(card, (WINDOW_WIDTH // 2 - 460, WINDOW_HEIGHT // 2 - 270))

        self.draw_text_with_shadow(surface, "HOLLOW KNIGHT & SILKSONG", self.font_large,
                                   (WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 - 215),
                                   color=COLOR_MASK_BONE, center=True)
        self.draw_text_with_shadow(surface, "WARRIOR: Press [TAB] or [V] to Switch  |  CONTROLS: Press [F1] to Switch Scheme", self.font_small,
                                   (WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 - 165),
                                   color=(180, 210, 235), center=True)

        # Character Choice Cards
        for idx, char_id in enumerate(['knight', 'hornet']):
            is_selected = (selected_character == char_id)
            box_x = WINDOW_WIDTH // 2 - 390 + idx * 400
            box_y = WINDOW_HEIGHT // 2 - 140
            box_w = 380
            box_h = 240

            card_bg = (24, 32, 50, 230) if is_selected else (16, 20, 32, 180)
            border_c = (100, 230, 255) if (is_selected and char_id == 'knight') else ((255, 80, 100) if is_selected else (60, 70, 90))

            card_surf = pygame.Surface((box_w, box_h), pygame.SRCALPHA)
            card_surf.fill(card_bg)
            pygame.draw.rect(card_surf, border_c, (0, 0, box_w, box_h), 3 if is_selected else 1, border_radius=12)
            surface.blit(card_surf, (box_x, box_y))

            if char_id == 'knight':
                name_col = COLOR_SOUL_CYAN if is_selected else (160, 180, 200)
                self.draw_text_with_shadow(surface, "THE KNIGHT", self.font_mid, (box_x + box_w // 2, box_y + 24), color=name_col, center=True)
                desc = [
                    "- Weapon: Silver Nail (Slash & Pogo)",
                    "- Dash: Mothwing Cloak air burst",
                    "- Spell: Vengeful Spirit soul blast",
                    "- Heal: Focus (channel SOUL)",
                    "- Playstyle: Balanced, grounded, classic"
                ]
            else:
                name_col = COLOR_SILK_RED if is_selected else (160, 180, 200)
                self.draw_text_with_shadow(surface, "HORNET (SILKSONG)", self.font_mid, (box_x + box_w // 2, box_y + 24), color=name_col, center=True)
                desc = [
                    "- Weapon: Long Needle & Silk thread",
                    "- Movement: Faster sprint & higher leaps",
                    "- Ability: Silk Needle Throw (piercing)",
                    "- Heal: Silk Bind (rapid weave)",
                    "- Playstyle: Agile, aerial, lightning fast"
                ]

            for d_i, line in enumerate(desc):
                self.draw_text_with_shadow(surface, line, self.font_small, (box_x + 18, box_y + 64 + d_i * 28),
                                           color=(220, 235, 245) if is_selected else (140, 155, 170))

            if is_selected:
                self.draw_text_with_shadow(surface, "[ SELECTED ]", self.font_small, (box_x + box_w // 2, box_y + box_h - 22),
                                           color=(255, 235, 120), center=True)

        # Active Scheme Notice
        if control_scheme == 'hollow_knight':
            scheme_info = "ACTIVE SCHEME: [F1] HOLLOW KNIGHT (Arrows=Move | Z=Jump | X=Attack | C=Dash | Hold A=Heal | S/D/F=Spell)"
        else:
            scheme_info = "ACTIVE SCHEME: [F1] WASD (A/D=Move | Space=Jump | J/LMB=Attack | K/Shift=Dash | Hold E/Q=Heal | U=Spell)"
        self.draw_text_with_shadow(surface, scheme_info, self.font_small,
                                   (WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 + 130),
                                   color=(255, 235, 140), center=True)

        pulse = abs(math.sin(anim_tick * 0.06))
        prompt_col = (int(120 + 135 * pulse), int(220 + 35 * pulse), 255)
        self.draw_text_with_shadow(surface, ">> PRESS SPACE OR ENTER TO DESCEND <<", self.font_mid,
                                   (WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 + 205), color=prompt_col, center=True)

    def draw_pause_screen(self, surface: pygame.Surface, character: str, control_scheme: str = 'hollow_knight'):
        veil = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.SRCALPHA)
        veil.fill((8, 12, 20, 200))
        surface.blit(veil, (0, 0))

        self.draw_text_with_shadow(surface, "RESTING", self.font_large, (WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 - 140),
                                   color=COLOR_SOUL_CYAN, center=True)
        char_name = "HORNET" if character == 'hornet' else "THE KNIGHT"
        self.draw_text_with_shadow(surface, f"Warrior: {char_name} (Press [V] or [TAB] to Switch)", self.font_mid,
                                   (WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 - 80), color=COLOR_MASK_BONE, center=True)

        scheme_name = "HOLLOW KNIGHT (Arrows + ZXCA)" if control_scheme == 'hollow_knight' else "WASD (WASD + Space/J/K/E)"
        self.draw_text_with_shadow(surface, f"Control Scheme: {scheme_name} (Press [F1] to Switch)", self.font_mid,
                                   (WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 - 40), color=(255, 225, 120), center=True)

        if control_scheme == 'hollow_knight':
            legend = [
                "Move: Arrow Keys (Left / Right)",
                "Jump: Z / Space  |  Attack: X (or LMB)",
                "Dash: C (or RMB)  |  Quick Spell: S, D, or F",
                "Focus Heal: Hold A (Channels SOUL/Silk into HP)",
                "Bench: UP Arrow  |  World Map: TAB or M"
            ]
        else:
            legend = [
                "Move: A (Left) / D (Right)  |  Aim: W (Up) / S (Down)",
                "Jump: Space  |  Attack: J (or LMB)",
                "Dash: K or Shift (or RMB)  |  Spell: U or I",
                "Focus Heal: Hold E or Q (Channels SOUL/Silk into HP)",
                "Bench: W  |  World Map: TAB or M"
            ]
        for i, line in enumerate(legend):
            self.draw_text_with_shadow(surface, line, self.font_small,
                                       (WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 + 10 + i * 26),
                                       color=(200, 225, 245), center=True)

        self.draw_text_with_shadow(surface, "Press P / Esc to Resume  |  Press R to Restart Chamber", self.font_small,
                                   (WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 + 165), color=(160, 180, 205), center=True)

    def draw_game_over_screen(self, surface: pygame.Surface):
        veil = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.SRCALPHA)
        veil.fill((28, 10, 14, 200))
        surface.blit(veil, (0, 0))

        self.draw_text_with_shadow(surface, "MASKS SHATTERED", self.font_large, (WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 - 50),
                                   color=(231, 76, 60), center=True)
        self.draw_text_with_shadow(surface, "Press SPACE or R to Awaken at Last Bench Checkpoint", self.font_mid,
                                   (WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 + 30), center=True)

    def draw_level_complete_screen(self, surface: pygame.Surface, geo_collected: int):
        veil = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.SRCALPHA)
        veil.fill((8, 26, 28, 190))
        surface.blit(veil, (0, 0))

        self.draw_text_with_shadow(surface, "CHAMBER CONQUERED", self.font_large, (WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 - 60),
                                   color=COLOR_SOUL_CYAN, center=True)
        self.draw_text_with_shadow(surface, f"Geo Collected: {geo_collected}", self.font_mid,
                                   (WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 + 10), color=COLOR_GEO_GOLD, center=True)
        self.draw_text_with_shadow(surface, "Press SPACE or ENTER for Next Chamber", self.font_mid,
                                   (WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 + 65), center=True)

    def draw_game_victory_screen(self, surface: pygame.Surface, total_geo: int, anim_tick: int):
        veil = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.SRCALPHA)
        veil.fill((10, 20, 35, 210))
        surface.blit(veil, (0, 0))

        pulse = abs(math.sin(anim_tick * 0.08))
        cyan_color = (int(120 + 130 * pulse), int(230 + 25 * pulse), 255)

        self.draw_text_with_shadow(surface, "HALLOWNEST CONQUERED", self.font_large, (WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 - 90),
                                   color=cyan_color, center=True)
        self.draw_text_with_shadow(surface, "You defeated the Great Husk Guard and restored balance!", self.font_mid,
                                   (WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 - 30), color=COLOR_MASK_BONE, center=True)
        self.draw_text_with_shadow(surface, f"Total Geo Gathered: {total_geo}", self.font_mid,
                                   (WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 + 30), color=COLOR_GEO_GOLD, center=True)
        self.draw_text_with_shadow(surface, "Press SPACE or ENTER to Play Again", self.font_mid,
                                   (WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 + 90), center=True)
