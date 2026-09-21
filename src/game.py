"""
Hollow Knight & Silksong: Hallownest Depths
Main game coordinator featuring:
- Official Hollow Knight keyboard controls (Z=Jump, X=Attack, C=Dash, A=Focus Heal, D/F=Spell, Tab/M=Map)
- 6 Expansive Stages with In-Game World Map System
- Safe ground respawn upon falling into spikes (no dragging!)
- Instant environmental enemy deaths on spikes
- Character selection (The Knight vs Hornet), benches, and water pools
"""

import sys
import pygame
from src.settings import (
    WINDOW_WIDTH,
    WINDOW_HEIGHT,
    FPS,
    TITLE,
    LEVELS
)
from src.audio import SoundManager
from src.particles import ParticleManager
from src.tilemap import AtmosphericBackground, Camera, Level
from src.player import Player
from src.ui import UIManager
from src.combat import SpellProjectile, ImpactShockwave
from src.lighting import LightingEngine
from src.map_system import MapSystem

STATE_TITLE = 'title'
STATE_PLAYING = 'playing'
STATE_PAUSED = 'paused'
STATE_LEVEL_CLEAR = 'level_clear'
STATE_GAME_OVER = 'game_over'
STATE_VICTORY = 'victory'

class Game:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption(TITLE)
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        self.clock = pygame.time.Clock()
        self.running = True

        # Systems
        self.sound_mgr = SoundManager()
        self.particle_mgr = ParticleManager()
        self.lighting = LightingEngine(WINDOW_WIDTH, WINDOW_HEIGHT)
        self.bg = AtmosphericBackground()
        self.ui = UIManager()
        self.map_system = MapSystem()

        # Character Choice: 'knight' or 'hornet'
        self.selected_character = 'knight'

        # Control Scheme: 'hollow_knight' (Default) or 'wasd'
        self.control_scheme = 'hollow_knight'

        # Game State
        self.state = STATE_TITLE
        self.current_level_idx = 0
        self.geo = 0
        self.anim_tick = 0
        self.hitstop_timer = 0

        self.projectiles: list[SpellProjectile] = []
        self.shockwaves: list[ImpactShockwave] = []

        self._load_level(self.current_level_idx)

    def _load_level(self, idx: int):
        self.current_level_idx = idx
        self.map_system.mark_stage_visited(self.current_level_idx)
        raw_layout = LEVELS[self.current_level_idx]
        self.level = Level(raw_layout)

        if not hasattr(self, 'player') or self.player is None:
            self.player = Player(*self.level.player_spawn, character=self.selected_character)
        else:
            self.player.character = self.selected_character
            self.player.reset(*self.level.player_spawn)

        self.camera = Camera(self.level.pixel_width, self.level.pixel_height)
        self.particle_mgr.particles.clear()
        self.particle_mgr.soul_wisps.clear()
        self.projectiles.clear()
        self.shockwaves.clear()
        self.hitstop_timer = 0

    def toggle_character(self):
        self.selected_character = 'hornet' if self.selected_character == 'knight' else 'knight'
        self.player.set_character(self.selected_character)
        self.sound_mgr.play('needle' if self.selected_character == 'hornet' else 'slash')

    def toggle_control_scheme(self):
        self.control_scheme = 'wasd' if self.control_scheme == 'hollow_knight' else 'hollow_knight'
        if self.control_scheme == 'hollow_knight':
            msg = "Controls: HOLLOW KNIGHT (Arrows Move | Z Jump | X Attack | C Dash | Hold A Heal | S/D/F Spell)"
        else:
            msg = "Controls: WASD (A/D Move | Space Jump | J/LMB Attack | K/Shift Dash | Hold E/Q Heal | U Spell)"
        self.player.feedback_message = msg
        self.player.feedback_timer = 90
        self.sound_mgr.play('geo')

    def run(self):
        while self.running:
            self.anim_tick += 1
            self.handle_events()
            self.update()
            self.draw()
            self.clock.tick(FPS)

        pygame.quit()
        sys.exit()

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
                return

            if event.type == pygame.KEYDOWN:
                # Toggle Control Scheme (F1 key - available in all states!)
                if event.key == pygame.K_F1:
                    self.toggle_control_scheme()
                    continue

                # Close map if open
                if self.map_system.is_open:
                    if event.key in (pygame.K_TAB, pygame.K_m, pygame.K_ESCAPE):
                        self.map_system.toggle()
                        continue

                if event.key == pygame.K_ESCAPE:
                    if self.state == STATE_PLAYING:
                        self.state = STATE_PAUSED
                    elif self.state == STATE_PAUSED:
                        self.state = STATE_PLAYING
                    elif self.state == STATE_TITLE:
                        self.running = False

                # Character Toggle (V key or TAB in title/pause)
                elif event.key in (pygame.K_v, pygame.K_TAB) and self.state in (STATE_TITLE, STATE_PAUSED):
                    self.toggle_character()

                elif self.state == STATE_TITLE:
                    if event.key in (pygame.K_SPACE, pygame.K_RETURN, pygame.K_z):
                        self.state = STATE_PLAYING

                elif self.state == STATE_PAUSED:
                    if event.key in (pygame.K_p, pygame.K_ESCAPE):
                        self.state = STATE_PLAYING
                    elif event.key == pygame.K_r:
                        self._load_level(self.current_level_idx)
                        self.state = STATE_PLAYING

                elif self.state == STATE_PLAYING:
                    # Toggle Map (TAB or M)
                    if event.key in (pygame.K_TAB, pygame.K_m):
                        self.map_system.toggle()

                    # ---------------------------------------------------------
                    # CONTROL SCHEME 1: OFFICIAL HOLLOW KNIGHT (ARROWS + ZXCA)
                    # ---------------------------------------------------------
                    elif self.control_scheme == 'hollow_knight':
                        # Jump: Z or Space
                        if event.key in (pygame.K_z, pygame.K_SPACE):
                            self.player.jump_buffer = 7
                        # Attack: X
                        elif event.key == pygame.K_x:
                            self.player.trigger_attack(self.sound_mgr)
                        # Dash: C
                        elif event.key == pygame.K_c:
                            self.player.trigger_dash(self.sound_mgr, self.particle_mgr)
                        # Cast Spell / Quick Cast: S, D, or F
                        elif event.key in (pygame.K_s, pygame.K_d, pygame.K_f):
                            proj = self.player.cast_spell(self.sound_mgr)
                            if proj:
                                self.projectiles.append(proj)
                        # Rest at Bench: UP Arrow (when near bench)
                        elif event.key == pygame.K_UP:
                            for bench in self.level.benches:
                                if abs(self.player.rect.centerx - bench.rect.centerx) < 48 and \
                                   abs(self.player.rect.bottom - bench.rect.bottom) < 24:
                                    self.player.sit_on_bench(bench.rect, self.sound_mgr)
                                    break

                    # ---------------------------------------------------------
                    # CONTROL SCHEME 2: WASD (WASD + SPACE/J/K/E - NO CONFLICT)
                    # ---------------------------------------------------------
                    else:
                        # Jump: Space
                        if event.key == pygame.K_SPACE:
                            self.player.jump_buffer = 7
                        # Attack: J
                        elif event.key == pygame.K_j:
                            self.player.trigger_attack(self.sound_mgr)
                        # Dash: K, Left Shift, Right Shift
                        elif event.key in (pygame.K_k, pygame.K_LSHIFT, pygame.K_RSHIFT):
                            self.player.trigger_dash(self.sound_mgr, self.particle_mgr)
                        # Cast Spell: U or I (NEVER triggers on A, S, or D!)
                        elif event.key in (pygame.K_u, pygame.K_i):
                            proj = self.player.cast_spell(self.sound_mgr)
                            if proj:
                                self.projectiles.append(proj)
                        # Rest at Bench: W (when near bench)
                        elif event.key == pygame.K_w:
                            for bench in self.level.benches:
                                if abs(self.player.rect.centerx - bench.rect.centerx) < 48 and \
                                   abs(self.player.rect.bottom - bench.rect.bottom) < 24:
                                    self.player.sit_on_bench(bench.rect, self.sound_mgr)
                                    break

                    # Switch warrior hotkey: V
                    if event.key == pygame.K_v:
                        self.toggle_character()
                    elif event.key == pygame.K_p:
                        self.state = STATE_PAUSED
                    elif event.key == pygame.K_r:
                        self._load_level(self.current_level_idx)

                elif self.state == STATE_LEVEL_CLEAR:
                    if event.key in (pygame.K_SPACE, pygame.K_RETURN, pygame.K_z):
                        self._load_level(self.current_level_idx + 1)
                        self.state = STATE_PLAYING

                elif self.state == STATE_GAME_OVER:
                    if event.key in (pygame.K_SPACE, pygame.K_RETURN, pygame.K_r, pygame.K_z):
                        # Respawn at last bench checkpoint!
                        self.player.reset()
                        self.state = STATE_PLAYING

                elif self.state == STATE_VICTORY:
                    if event.key in (pygame.K_SPACE, pygame.K_RETURN, pygame.K_r, pygame.K_z):
                        self.geo = 0
                        self._load_level(0)
                        self.state = STATE_PLAYING

            elif event.type == pygame.MOUSEBUTTONDOWN:
                if self.state == STATE_TITLE:
                    mx, my = event.pos
                    if my > WINDOW_HEIGHT // 2 - 140 and my < WINDOW_HEIGHT // 2 + 100:
                        if mx < WINDOW_WIDTH // 2:
                            self.selected_character = 'knight'
                        else:
                            self.selected_character = 'hornet'
                        self.player.set_character(self.selected_character)
                elif self.state == STATE_PLAYING and not self.map_system.is_open:
                    if event.button == 1:
                        self.player.trigger_attack(self.sound_mgr)
                    elif event.button == 3:
                        self.player.trigger_dash(self.sound_mgr, self.particle_mgr)
                    elif event.button == 2:
                        proj = self.player.cast_spell(self.sound_mgr)
                        if proj:
                            self.projectiles.append(proj)

    def update(self):
        self.bg.update()

        if self.state != STATE_PLAYING or self.map_system.is_open:
            return

        if self.hitstop_timer > 0:
            self.hitstop_timer -= 1
            return

        keys = pygame.key.get_pressed()
        self.player.handle_input(keys, self.control_scheme)

        self.level.update(self.player.rect, self.sound_mgr, self.camera, self.particle_mgr)

        self.player.update(
            self.level.solid_rects,
            self.level.water_rects,
            self.level.moving_platforms,
            self.level.hazard_spikes,
            self.particle_mgr,
            self.sound_mgr
        )

        self.particle_mgr.update(self.player.rect.center)
        self.shockwaves = [s for s in self.shockwaves if s.update()]

        # Update Projectiles
        self.projectiles = [p for p in self.projectiles if p.update()]
        for proj in self.projectiles:
            for enemy in self.level.enemies:
                if not enemy.dead and proj.rect.colliderect(enemy.rect) and enemy not in proj.hit_entities:
                    proj.hit_entities.add(enemy)
                    knock_dir = 1 if proj.facing_right else -1
                    killed = enemy.take_damage(proj.damage, knock_dir)
                    self.sound_mgr.play('nail_hit')
                    self.particle_mgr.spawn_nail_spark(enemy.rect.centerx, enemy.rect.centery, knock_dir)
                    self.shockwaves.append(ImpactShockwave(enemy.rect.centerx, enemy.rect.centery, 36))
                    self.camera.shake(6.5)
                    if killed:
                        self.geo += 5
                        self.sound_mgr.play('geo')
                        self.particle_mgr.spawn_enemy_defeat(enemy.rect.centerx, enemy.rect.centery)

        # Nail / Needle Combat
        slash = self.player.active_slash
        if slash:
            for enemy in self.level.enemies:
                if not enemy.dead and slash.rect.colliderect(enemy.rect) and enemy not in slash.hit_entities:
                    slash.hit_entities.add(enemy)
                    knock_dir = 1 if self.player.facing_right else -1

                    killed = enemy.take_damage(slash.damage, knock_dir)
                    self.sound_mgr.play('nail_hit')
                    self.particle_mgr.spawn_nail_spark(enemy.rect.centerx, enemy.rect.centery, knock_dir)
                    self.shockwaves.append(ImpactShockwave(enemy.rect.centerx, enemy.rect.centery, 40))
                    self.player.gain_soul()
                    self.particle_mgr.spawn_soul_absorb(enemy.rect.centerx, enemy.rect.centery,
                                                        self.player.rect.centerx, self.player.rect.centery)

                    self.hitstop_timer = 4
                    self.camera.shake(6.0)

                    if slash.direction == 'down':
                        self.player.execute_pogo(self.sound_mgr, self.particle_mgr)
                    elif slash.direction == 'forward':
                        self.player.vx = -knock_dir * 3.6

                    if killed:
                        self.geo += 5
                        self.sound_mgr.play('geo')
                        self.particle_mgr.spawn_enemy_defeat(enemy.rect.centerx, enemy.rect.centery)

            # Downward Pogo on Spikes
            if slash.direction == 'down' and not slash.hit_spikes:
                for hit_rect, _ in self.level.hazard_spikes:
                    if slash.rect.colliderect(hit_rect):
                        slash.hit_spikes = True
                        self.player.execute_pogo(self.sound_mgr, self.particle_mgr)
                        self.shockwaves.append(ImpactShockwave(slash.rect.centerx, hit_rect.top, 36))
                        self.hitstop_timer = 3
                        self.camera.shake(4.5)
                        break

        # Contact Damage from Enemies
        for enemy in self.level.enemies:
            if not enemy.dead and self.player.rect.colliderect(enemy.rect):
                dead = self.player.take_damage(self.sound_mgr, self.particle_mgr)
                self.hitstop_timer = 4
                self.camera.shake(9.5)
                if dead:
                    self.state = STATE_GAME_OVER
                    self.sound_mgr.play('game_over')
                break

        # -------------------------------------------------------------
        # SPIKE HAZARD COLLISION: WARP TO SAFE GROUND (NO DRAGGING!)
        # -------------------------------------------------------------
        # If player hit hazard spikes and didn't pogo them:
        if not (slash and slash.direction == 'down' and slash.hit_spikes):
            for hit_rect, _ in self.level.hazard_spikes:
                if self.player.rect.colliderect(hit_rect):
                    dead = self.player.take_damage(self.sound_mgr, self.particle_mgr)
                    self.hitstop_timer = 4
                    self.camera.shake(9.5)
                    # Warp back to safe solid ledge immediately!
                    self.player.warp_to_safe_ground()
                    if dead:
                        self.state = STATE_GAME_OVER
                        self.sound_mgr.play('game_over')
                    break

        # Geo Pickup
        for coin in self.level.coins:
            if not coin.collected and self.player.rect.colliderect(coin.rect):
                coin.collected = True
                self.geo += 1
                self.sound_mgr.play('geo')
                self.particle_mgr.spawn_pogo_spark(coin.rect.centerx, coin.rect.centery)

        # Fall into abyss
        if self.player.rect.top > self.level.pixel_height + 80:
            self.state = STATE_GAME_OVER
            self.sound_mgr.play('game_over')

        # Archway Exit to Next Stage
        if self.level.portal and self.player.rect.colliderect(self.level.portal.rect):
            if self.level.boss and not self.level.boss.dead:
                pass
            else:
                self.sound_mgr.play('win')
                if self.current_level_idx + 1 < len(LEVELS):
                    self.state = STATE_LEVEL_CLEAR
                else:
                    self.state = STATE_VICTORY

        self.camera.update(self.player.rect)

    def draw(self):
        cam_offset = self.camera.get_offset()
        cam_x, cam_y = cam_offset

        # 1. Background
        self.bg.draw(self.screen, cam_offset)

        # 2. World Tiles, Water & Benches
        self.level.draw(self.screen, cam_offset)

        # 3. Projectiles
        for proj in self.projectiles:
            proj.draw(self.screen, cam_offset)

        # 4. Particles & Shockwaves
        for shock in self.shockwaves:
            shock.draw(self.screen, cam_offset)
        self.particle_mgr.draw(self.screen, cam_offset)

        # 5. Character
        if self.state != STATE_GAME_OVER:
            self.player.draw(self.screen, cam_offset)

        # 6. Soft Bloom Ambiance
        self.lighting.begin_frame()
        for coin in self.level.coins:
            if not coin.collected:
                self.lighting.add_light(coin.rect.centerx - cam_x, coin.rect.centery - cam_y, 70, (255, 215, 80), 90)
        if self.level.portal:
            self.lighting.add_light(self.level.portal.rect.centerx - cam_x, self.level.portal.rect.centery - cam_y, 140, (64, 224, 208), 120)
        self.lighting.draw(self.screen)

        # 7. Check if near bench
        is_near_bench = False
        for bench in self.level.benches:
            if abs(self.player.rect.centerx - bench.rect.centerx) < 48 and \
               abs(self.player.rect.bottom - bench.rect.bottom) < 24:
                is_near_bench = True
                break

        # 8. HUD
        self.ui.draw_hud(
             self.screen,
             self.player.health,
             self.player.max_health,
             self.player.soul,
             self.player.max_soul,
             self.geo,
             self.current_level_idx,
             len(LEVELS),
             self.player.character,
             is_near_bench,
             self.player.is_sitting,
             self.player.feedback_message if self.player.feedback_timer > 0 else "",
             self.level.boss,
             self.control_scheme
         )

        # 9. Map Overlay
        if self.map_system.is_open:
            self.map_system.draw(
                self.screen,
                self.current_level_idx,
                self.player.character,
                self.anim_tick,
                self.ui.font_large,
                self.ui.font_mid,
                self.ui.font_small
            )

        # 10. Overlays
        if self.state == STATE_TITLE:
            self.ui.draw_title_screen(self.screen, self.selected_character, self.anim_tick, self.control_scheme)
        elif self.state == STATE_PAUSED:
            self.ui.draw_pause_screen(self.screen, self.player.character, self.control_scheme)
        elif self.state == STATE_LEVEL_CLEAR:
            self.ui.draw_level_complete_screen(self.screen, self.geo)
        elif self.state == STATE_GAME_OVER:
            self.ui.draw_game_over_screen(self.screen)
        elif self.state == STATE_VICTORY:
            self.ui.draw_game_victory_screen(self.screen, self.geo, self.anim_tick)

        pygame.display.flip()
